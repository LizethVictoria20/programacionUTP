let session = null;
let renderController = null;
let renderTimer = null;
let previewUrl = null;
let originalUrl = null;
let originalWidth = 0;
let originalHeight = 0;
let picking = false;
let renderSeq = 0;

const $ = id => document.getElementById(id);

function applyTheme(theme) {
    const dark = theme === 'dark';
    document.documentElement.dataset.theme = theme;
    $('themeIcon').textContent = dark ? '☀' : '☾';
    $('themeToggle').setAttribute(
        'aria-label',
        dark ? 'Activar modo claro' : 'Activar modo oscuro'
    );
    $('themeToggle').setAttribute(
        'title',
        dark ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro'
    );
}

const savedTheme = (() => {
    try {
        return localStorage.getItem('pixellab-theme');
    } catch {
        return null;
    }
})();

applyTheme(
    savedTheme ||
    (matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')
);

$('themeToggle').addEventListener('click', () => {
    const next =
        document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';

    applyTheme(next);

    try {
        localStorage.setItem('pixellab-theme', next);
    } catch {}
});

const sliders = [
    ['brightness', 'Brillo', -100, 100, 0, 1, ''],
    ['contrast', 'Contraste', 0, 3, 1, .05, '×'],
    ['rotation', 'Rotación', 0, 360, 0, 1, '°'],
    ['threshold', 'Umbral', 0, 255, 128, 1, ''],
    ['zoom', 'Factor de zoom', 1, 8, 1, .1, '×'],
    ['transparency', 'Transparencia', 0, 100, 50, 1, '%']
];

function addSlider(parent, [id, label, min, max, value, step, suffix]) {
    const div = document.createElement('div');
    div.className = 'sliderline';
    div.innerHTML =
        `<div class="sliderlabel">` +
        `<span>${label}</span>` +
        `<output id="${id}Value">${value}${suffix}</output>` +
        `</div>` +
        `<input type="range" id="${id}" min="${min}" max="${max}" ` +
        `step="${step}" value="${value}">`;

    $(parent).append(div);

    $(id).addEventListener('input', () => {
        $(id + 'Value').textContent = $(id).value + suffix;
        queueRender();
    });
}

sliders.slice(0, 3).forEach(slider => addSlider('controls', slider));
addSlider('thresholdControl', sliders[3]);
addSlider('zoomControl', sliders[4]);
addSlider('transparencyControl', sliders[5]);

const fields = [
    'zone',
    'red',
    'green',
    'blue',
    'cyan',
    'magenta',
    'yellow',
    'negative',
    'binary',
    'x',
    'y'
];

fields.forEach(id => $(id).addEventListener('input', queueRender));

function toast(message) {
    $('toast').textContent = message;
    $('toast').style.display = 'block';
    setTimeout(() => $('toast').style.display = 'none', 3500);
}

function form() {
    const f = new FormData();
    f.append('session', session);

    for (const [id] of sliders) {
        f.append(
            id,
            id === 'transparency' ? Number($(id).value) / 100 : $(id).value
        );
    }

    for (const id of fields) {
        f.append(
            id,
            $(id).type === 'checkbox'
                ? String($(id).checked)
                : $(id).value
        );
    }

    return f;
}

async function api(url, body, signal) {
    const response = await fetch(url, {
        method: 'POST',
        body,
        signal
    });

    if (!response.ok) {
        let msg = 'Error al procesar la solicitud';

        try {
            msg = (await response.json()).error || msg;
        } catch {}

        throw new Error(msg);
    }

    return response;
}

function queueRender() {
    if (!session) {
        return;
    }

    clearTimeout(renderTimer);
    renderTimer = setTimeout(render, 220);
}

async function render() {
    if (!session) {
        return;
    }

    if (renderController) {
        renderController.abort();
    }

    const ctrl = new AbortController();
    renderController = ctrl;
    const seq = ++renderSeq;

    $('status').textContent = '◌ Procesando…';
    $('loading').hidden = false;

    try {
        const response = await api('/api/render', form(), ctrl.signal);
        const blob = await response.blob();

        if (ctrl.signal.aborted || seq !== renderSeq) {
            return;
        }

        const url = URL.createObjectURL(blob);
        $('preview').src = url;
        $('preview').hidden = false;
        $('empty').hidden = true;

        if (previewUrl) {
            URL.revokeObjectURL(previewUrl);
        }

        previewUrl = url;
        $('status').textContent = '● Vista actualizada';
    } catch (e) {
        if (e.name !== 'AbortError') {
            toast(e.message);
            $('status').textContent = '● Error';
        }
    } finally {
        if (seq === renderSeq) {
            $('loading').hidden = true;
        }
    }
}

async function loadMain(file) {
    if (!file) {
        return;
    }

    if (!/\.(jpe?g|png|bmp)$/i.test(file.name)) {
        toast('Selecciona JPG, PNG o BMP');
        return;
    }

    const f = new FormData();
    f.append('image', file);

    try {
        const response = await api('/api/upload', f);
        const data = await response.json();

        session = data.session;
        originalWidth = data.width;
        originalHeight = data.height;

        if (originalUrl) {
            URL.revokeObjectURL(originalUrl);
        }

        originalUrl = URL.createObjectURL(file);
        $('compare').disabled = false;
        $('pickZoom').disabled = false;
        $('filename').textContent = file.name;
        $('dimensions').textContent =
            `${data.width} × ${data.height} PX`;
        $('secondname').textContent = 'Sin segunda imagen';

        resetControls();
        queueRender();
    } catch (err) {
        toast(err.message);
    }
}

$('mainFile').addEventListener('change', event => {
    loadMain(event.target.files[0]);
});

$('secondFile').addEventListener('change', async event => {
    const file = event.target.files[0];

    if (!file) {
        return;
    }

    if (!session) {
        toast('Primero carga la imagen principal');
        return;
    }

    const f = new FormData();
    f.append('session', session);
    f.append('image', file);

    try {
        await api('/api/secondary', f);
        $('secondname').textContent = file.name;
        queueRender();
    } catch (err) {
        toast(err.message);
    }
});

function resetControls() {
    for (const [id, , , , value, , suffix] of sliders) {
        $(id).value = value;
        $(id + 'Value').textContent = value + suffix;
    }

    for (const id of fields) {
        const el = $(id);

        if (el.type === 'checkbox') {
            el.checked = ['red', 'green', 'blue'].includes(id);
        } else if (id === 'zone') {
            el.value = 'Ninguna';
        } else {
            el.value = 0;
        }
    }
}

$('reset').addEventListener('click', () => {
    resetControls();
    queueRender();
});

$('download').addEventListener('click', async () => {
    if (!session) {
        toast('Primero carga una imagen');
        return;
    }

    try {
        const response = await api('/api/download', form());
        const url = URL.createObjectURL(await response.blob());
        const a = document.createElement('a');

        a.href = url;
        a.download = 'imagen_editada.png';
        document.body.append(a);
        a.click();
        a.remove();

        setTimeout(() => URL.revokeObjectURL(url), 2000);
    } catch (error) {
        toast(error.message);
    }
});

$('hist').addEventListener('click', async () => {
    if (!session) {
        toast('Primero carga una imagen');
        return;
    }

    try {
        const response = await api('/api/histogram', form());
        const url = URL.createObjectURL(await response.blob());

        $('histImg').src = url;
        $('histDialog').showModal();
        $('histImg').onload = () => URL.revokeObjectURL(url);
    } catch (error) {
        toast(error.message);
    }
});

$('closeHist').addEventListener('click', () => {
    $('histDialog').close();
});

// Navegación por categorías; el modo Todas permite acceder a cada herramienta.
document.querySelectorAll('.tooltab').forEach(tab => {
    tab.addEventListener('click', () => {
        document.querySelectorAll('.tooltab').forEach(tool =>
            tool.classList.toggle('active', tool === tab)
        );

        document.querySelectorAll('.sidebar section').forEach(section => {
            section.hidden =
                tab.dataset.panel !== 'all' &&
                section.dataset.group !== tab.dataset.panel &&
                section.dataset.group !== 'file';
        });
    });
});

// Comparación momentánea con la imagen sin editar.
function compare(show) {
    if (!session || !originalUrl) {
        return;
    }

    $('preview').src = show ? originalUrl : previewUrl || originalUrl;
    $('viewMode').textContent = show ? 'Original' : 'Resultado';
    $('compare').classList.toggle('active', show);
}

$('compare').addEventListener('pointerdown', event => {
    event.preventDefault();
    compare(true);
});

['pointerup', 'pointerleave', 'pointercancel'].forEach(event => {
    $('compare').addEventListener(event, () => compare(false));
});

$('compare').addEventListener('keydown', event => {
    if (event.code === 'Space' || event.code === 'Enter') {
        event.preventDefault();
        compare(true);
    }
});

$('compare').addEventListener('keyup', () => compare(false));

// Selección visual del punto de zoom en coordenadas de la imagen original.
$('pickZoom').addEventListener('click', () => {
    if (!session) {
        return;
    }

    picking = !picking;
    $('stage').classList.toggle('selecting', picking);
    $('pickZoom').classList.toggle('active', picking);
    $('zoomHint').textContent = picking
        ? 'Haz clic en la imagen para elegir las coordenadas X e Y'
        : 'Arrastra una imagen JPG, PNG o BMP al lienzo';
});

$('preview').addEventListener('click', event => {
    if (!picking) {
        return;
    }

    const rect = event.currentTarget.getBoundingClientRect();
    const x = Math.round(
        (event.clientX - rect.left) / rect.width * originalWidth
    );
    const y = Math.round(
        (event.clientY - rect.top) / rect.height * originalHeight
    );

    $('x').value = Math.max(0, Math.min(originalWidth - 1, x));
    $('y').value = Math.max(0, Math.min(originalHeight - 1, y));
    picking = false;

    $('stage').classList.remove('selecting');
    $('pickZoom').classList.remove('active');
    $('zoomHint').textContent =
        `Punto seleccionado: X ${$('x').value}, Y ${$('y').value}`;

    queueRender();
});

// Arrastrar y soltar una imagen en el lienzo.
const stage = $('stage');

['dragenter', 'dragover'].forEach(name => {
    stage.addEventListener(name, event => {
        event.preventDefault();
        stage.classList.add('dragging');
        $('dropHint').hidden = false;
    });
});

['dragleave', 'drop'].forEach(name => {
    stage.addEventListener(name, event => {
        event.preventDefault();
        stage.classList.remove('dragging');
        $('dropHint').hidden = true;
    });
});

stage.addEventListener('drop', event => {
    const file = event.dataTransfer?.files?.[0];

    if (file) {
        loadMain(file);
    }
});

// Atajos de teclado: Cmd/Ctrl+O para cargar y Cmd/Ctrl+S para exportar.
document.addEventListener('keydown', event => {
    if (!(event.metaKey || event.ctrlKey)) {
        return;
    }

    if (event.key.toLowerCase() === 'o') {
        event.preventDefault();
        $('mainFile').click();
    } else if (event.key.toLowerCase() === 's') {
        event.preventDefault();
        $('download').click();
    }
});
