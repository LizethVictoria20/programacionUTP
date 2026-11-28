import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from scipy import stats
from estadistica import sample_size, describe, fit
from didactica import idea, lectura, cuidado, descripcion, fuerza, hacer, formula, ejemplo, concluir, error_comun, consejos, checklist


def render(page, steps, out, CF, M, valid, chart, download):
    st.header(page)
    pop = out.loc[valid(out[CF]).all(axis=1)].copy()
    if len(pop) < 500:
        st.error('Se requieren al menos 500 filas válidas.'); return
    with st.sidebar:
        st.subheader('Configuración estadística')
        B = st.slider('Margen de error (%)', 1, 15, 5, help='Más margen = muestra más pequeña.') / 100
        seed = int(st.number_input('Semilla aleatoria', 0, 1000000, 42, help='Misma semilla = misma muestra (reproducible).'))
        target = st.selectbox('Variable para estimar la media', CF, index=0)
        x = st.selectbox('Predictora X', CF, index=CF.index('Aug'))
        ys = [c for c in CF if c != x]
        y = st.selectbox('Respuesta Y', ys, index=ys.index('Sep') if x != 'Sep' else 0)
    N = len(pop); n = sample_size(N, B); sample = pop.sample(n=n, random_state=seed)
    a, p = sample[target], pop[target]; mu = p.mean()
    se = a.std(ddof=1) / np.sqrt(n) * np.sqrt(1 - n / N)
    z95, z99 = stats.norm.ppf(.975), stats.norm.ppf(.995)
    intervals = pd.DataFrame([{'Confianza': f'{c:.0%}', 'Inferior': a.mean() - z * se, 'Superior': a.mean() + z * se, 'Ancho': 2 * z * se}
                              for c, z in [(.95, z95), (.99, z99)]])
    nm = lambda k: 'anual' if k == CF[0] else M.get(k, k).lower()
    phase = steps.index(page) - 3
    st.caption(f'Población analítica: {N:,} centros con los 13 CF válidos (de {len(out):,} depurados) · muestra n = {n} · variable: {target}'.replace(',', '.'))

    r = None
    try:
        r, pred, resid, syx = fit(sample, x, y)
    except ValueError as exc:
        if phase >= 5: st.error(str(exc)); return
    if r is not None:
        q1, mx = sample[x].quantile(.25), sample[x].mean(); hi = min(mx + sample[x].std(), sample[x].max())
        fav, adv = (q1, hi) if r.slope >= 0 else (hi, q1)
        J_q1, J_hi = 'Q1: el 25% de centros con menor CF', 'Media + 1 desviación estándar (+2S superaría el máximo de 100)'
        sc = pd.DataFrame({'Escenario': ['Optimista', 'Real', 'Pesimista'], 'X': [fav, mx, adv],
                           'Justificación': [J_q1, 'Media de X', J_hi] if r.slope >= 0 else [J_hi, 'Media de X', J_q1]})
        sc['Y predicha'] = r.intercept + r.slope * sc.X

    # ───────────── FASE 2 ─────────────
    if phase == 2:
        descripcion('elegir, al azar, una parte de la población en lugar de analizarla completa. Es lo que hace posible estudiar miles de elementos con un esfuerzo razonable.', 'cuántos elementos hay que tomar (el tamaño de muestra n) y si la muestra obtenida se parece a la población, para poder confiar en lo que digamos a partir de ella.', f'nuestra población son los {N} centros de datos con los 13 CF válidos. Calculamos que basta revisar n = {n} y los sorteamos con muestreo aleatorio simple. Desde la Fase 4 en adelante, todo el análisis inferencial se hace con esta muestra.')
        idea('¿Cuántos centros necesito revisar para no revisarlos todos?',
             f'Tenemos {N:,} centros. Con una muestra bien elegida de {n} podemos conocer a toda la población con un error pequeño.'.replace(',', '.'))
        hacer(['**Calcular n:** cuántos centros necesitamos revisar (95% de confianza).', '**Sortear** n centros al azar: todos con la misma probabilidad (MAS sin reemplazo).', '**Verificar** que la muestra se parece a la población (media y desviación).'])
        formula(r'n=\left\lceil\frac{N\,z^2\,p(1-p)}{B^2(N-1)+z^2\,p(1-p)}\right\rceil', {'n': 'tamaño de muestra que buscamos', 'N': f'población total ({N} centros)', 'z': '1,96: valor para 95% de confianza', 'p': '0,5: suposición más cautelosa (da el n más grande)', 'B': f'margen de error que aceptamos ({B:.0%})'})
        c, d, e = st.columns(3); c.metric('Población N', f'{N:,}'.replace(',', '.')); d.metric('Muestra n', n); e.metric('Fracción muestreada', f'{n/N:.1%}')
        st.write(f'**Con tus números:** n = ⌈{N}·1,96²·0,25 / ({B:g}²·{N-1} + 1,96²·0,25)⌉ = **{n}**.')
        st.subheader(':material/tune: Experimento: ¿cuánto cuesta ser más preciso?')
        grid = pd.DataFrame({'Margen de error (%)': range(1, 16)}); grid['n necesario'] = [sample_size(N, m / 100) for m in grid['Margen de error (%)']]
        fig = px.line(grid, x='Margen de error (%)', y='n necesario', markers=True)
        fig.add_scatter(x=[B * 100], y=[n], mode='markers', marker=dict(size=16, color='#C0392B'), name='Tu elección'); chart(fig)
        lectura(f'Con 10% de margen bastan {sample_size(N, .10)} centros; con 5%, {sample_size(N, .05)}; con 1%, {sample_size(N, .01)}. Reducir el error cuesta cada vez más muestra.')
        st.subheader('¿Se parece la muestra a la población?')
        cmp = pd.DataFrame({'Población': [p.mean(), p.std(ddof=0)], 'Muestra': [a.mean(), a.std()]}, index=['Media', 'Desv. estándar'])
        cmp['Diferencia %'] = 100 * (cmp.Muestra - cmp.Población) / cmp.Población; st.dataframe(cmp.round(4))
        dm = abs(cmp.loc['Media', 'Diferencia %'])
        lectura(f'La media muestral difiere {dm:.1f}% de la real. ' + ('Es pequeña: no hay señal de sesgo severo.' if dm < 5 else 'Es notable: prueba otra semilla o revisa la variable.'))
        cuidado('El margen B de la fórmula es para una proporción. Para la media de CF sirve como guía, pero no garantiza ese error exacto.')
        ejemplo('Calculando n con tus números', [f'Numerador: N·z²·p(1−p) = {N}·1,96²·0,25 = {N*1.96**2*.25:.1f}', f'Denominador: B²(N−1) + z²·p(1−p) = {B:g}²·{N-1} + 0,96 = {B**2*(N-1)+1.96**2*.25:.2f}', f'Cociente = {N*1.96**2*.25/(B**2*(N-1)+1.96**2*.25):.1f} → se redondea hacia arriba: n = {n}'])
        concluir(f'Basta revisar {n} de {N} centros ({n/N:.0%}) para estimar con 95% de confianza, y la muestra se parece a la población (media {a.mean():.2f} vs. {p.mean():.2f}).')
        error_comun('Creer que más muestra es siempre mejor: pasar de 5% a 1% de margen exige muchísimos más centros por una mejora pequeña.')


        with st.expander('Ver la muestra'): st.dataframe(sample)
        download('Descargar muestra', sample.reset_index(names='Fila original (índice 0)'), 'muestra.csv'); return

    # ───────────── FASE 3 ─────────────
    if phase == 3:
        descripcion('resumir los datos con números (media, mediana, desviación, cuartiles…) y gráficos (histograma, boxplot) para ver cómo se comportan, sin sacar todavía conclusiones sobre la población.', 'dónde se concentran los valores, cuánto varían, si hay valores extremos y qué forma tiene la distribución; además, comprobar que la muestra se parece a la población.', f'describimos el CF ({nm(target)}) de los centros. En la población el promedio es {p.mean():.2f} y la mediana {p.median():.2f}. Con eso sabemos cómo es la escasez de agua en los centros antes de estimar o predecir nada.')
        idea('¿Cómo es el estrés hídrico de los centros "en promedio" y qué tan distintos son entre sí?',
             'La estadística descriptiva resume miles de números en unas pocas medidas y gráficos que se entienden de un vistazo.')
        hacer(['**Medir** el centro, la dispersión y la forma de los CF.', '**Dibujar** histograma, polígono y boxplot.', '**Comparar** población vs. muestra y revisar las categorías.'])
        t1, t2, t3 = st.tabs([':material/straighten: Medidas', ':material/bar_chart: Gráficos', ':material/category: Categorías'])
        with t1:
            tab = pd.DataFrame({'Población': describe(p, True), 'Muestra': describe(a)}); st.dataframe(tab.astype(str)); download('Descargar medidas', tab.reset_index(names='Medida'), 'descriptiva.csv')
            with st.expander('¿Qué responde cada medida?'):
                st.table(pd.DataFrame({'Medida': ['Media', 'Mediana', 'Moda', 'Desv. estándar', 'CV', 'Cuartiles', 'Asimetría', 'Curtosis'],
                                       '¿Qué responde?': ['Punto de equilibrio de los datos', 'El valor del centro: la mitad queda debajo', 'El valor más repetido',
                                                          'Distancia típica a la media', 'Variación relativa a la media (%)', 'Cortan los datos en 4 partes iguales',
                                                          '>0: cola larga a la derecha (pocos valores muy altos)', '>0: más valores extremos que una normal']}))
            sk = a.skew(); share = (a >= 99.99).mean()
            lectura(f'Media {a.mean():.2f} {"mayor" if a.mean() > a.median() else "menor"} que la mediana {a.median():.2f} y asimetría {sk:.2f}: ' +
                    ('la distribución tiene cola a la derecha: pocos centros en zonas de escasez muy alta jalan el promedio hacia arriba.' if sk > .5 else 'la distribución es bastante simétrica.' if sk >= -.5 else 'la cola está a la izquierda.') +
                    f' El {share:.1%} de la muestra está en el tope del modelo (CF = 100).')
        with t2:
            both = pd.concat([pd.DataFrame({'CF': p, 'Grupo': 'Población'}), pd.DataFrame({'CF': a, 'Grupo': 'Muestra'})])
            chart(px.histogram(both, x='CF', color='Grupo', histnorm='probability density', barmode='overlay', opacity=.55, title='Histograma: ¿dónde se concentran los CF?'))
            chart(px.box(both, x='Grupo', y='CF', title='Boxplot: caja = 50% central, puntos = atípicos'))
            edges = np.linspace(min(p.min(), a.min()), max(p.max(), a.max()) + 1e-9, 21); ctr = (edges[:-1] + edges[1:]) / 2
            fr = pd.DataFrame({'CF': ctr, 'Población': np.histogram(p, edges)[0] / N, 'Muestra': np.histogram(a, edges)[0] / n}); chart(px.line(fr, x='CF', y=['Población', 'Muestra'], markers=True, title='Polígono de frecuencias'))
            lectura('Si las dos curvas casi se superponen, la muestra reproduce bien la forma de la población.')
        with t3:
            cat = st.selectbox('Variable categórica', [c for c in ['State', 'County', 'City', 'eGRID'] if c in pop])
            cnt = pd.concat([pop[cat].value_counts(normalize=True).rename('Población'), sample[cat].value_counts(normalize=True).rename('Muestra')], axis=1).fillna(0).sort_values('Población', ascending=False).head(10)
            chart(px.bar(cnt.rename_axis(cat).reset_index(), x=cat, y=['Población', 'Muestra'], barmode='group'))
            lectura(f'Los 10 principales valores de {cat} concentran {cnt.Población.sum():.0%} de la población.')
        ejemplo('Qué tan dispersos son los CF', [f'Desviación estándar = {a.std():.2f} y media = {a.mean():.2f}', f'Coeficiente de variación = {a.std():.2f} / {a.mean():.2f} = {a.std()/a.mean():.0%}', f'Mediana = {a.median():.2f}: la mitad de los centros tiene CF por debajo de ese valor'])
        concluir(f'Los centros no están en las mismas condiciones: el CF típico (mediana {a.median():.2f}) es distinto del promedio ({a.mean():.2f}) porque unos pocos centros tienen escasez de agua muy alta.')
        error_comun('Quedarse solo con el promedio: cuando hay valores extremos, la mediana cuenta mejor lo que le pasa a un centro típico.')

        return

    # ───────────── FASE 4 ─────────────
    if phase == 4:
        descripcion('usar una muestra para sacar conclusiones sobre toda la población (inferir). Como no podemos medir todo, estimamos con un valor y decimos qué tan seguros estamos.', 'estimar un parámetro desconocido —aquí, la media del CF— y construir un intervalo de confianza: un rango donde probablemente está el valor real.', f'queremos conocer el CF medio de los {N} centros, pero solo analizamos {n}. Con la media muestral ({a.mean():.2f}) estimamos la media real y la acompañamos de intervalos al 95% y 99% para saber qué tan precisa es.')
        idea('¿Cuál es el CF medio de TODOS los centros si solo vimos una muestra?',
             'No damos un solo número: damos un rango donde creemos que está la media real, con un nivel de confianza.')
        hacer(['**Estimar** la media real con la media de la muestra.', '**Medir** cuánto puede equivocarse esa estimación (error estándar).', '**Construir** un rango con 95% y 99% de confianza.'])
        formula(r'SE=\frac{s}{\sqrt n}\sqrt{1-\frac nN}\qquad IC=\bar x\pm z\cdot SE', {'x̄': 'media de la muestra (nuestra estimación)', 's': 'desviación estándar de la muestra', 'n, N': 'tamaño de muestra y de población', '√(1 − n/N)': 'corrección por población finita', 'z': '1,96 para 95%; 2,58 para 99%', 'SE': 'error estándar: cuánto cambia x̄ de muestra en muestra'})
        c, d, e = st.columns(3); c.metric('Estimación puntual x̄', f'{a.mean():.3f}'); d.metric('Error estándar', f'{se:.3f}'); e.metric('Media real (población)', f'{mu:.3f}')
        st.dataframe(intervals.round(3), hide_index=True); download('Descargar intervalos', intervals, 'intervalos.csv')
        i95 = intervals.iloc[0]
        lectura(f'Con 95% de confianza, el CF medio {nm(target)} está entre {i95.Inferior:.2f} y {i95.Superior:.2f}. '
                f'El de 99% es más ancho ({intervals.iloc[1].Ancho:.2f} vs {i95.Ancho:.2f}): para estar más seguros necesitamos un rango más amplio. ' +
                ('La media real cae dentro del intervalo.' if i95.Inferior <= mu <= i95.Superior else 'Esta vez la media real quedó fuera del intervalo (ocurre en cerca del 5% de los casos).'))
        st.subheader(':material/science: Experimento: ¿qué significa realmente “95% de confianza”?')
        st.write('Repetimos el muestreo muchas veces. Cada línea es el intervalo de una muestra distinta; **roja** = no atrapó la media real.')
        k = st.slider('Número de muestras', 20, 200, 100, 10)
        if 'rep' not in st.session_state: st.session_state.rep = 0
        if st.button('Repetir experimento', icon=':material/replay:'): st.session_state.rep += 1
        rng = np.random.default_rng(seed + st.session_state.rep); pv = p.to_numpy(); rows = []
        for i in range(k):
            s = pv[rng.choice(N, n, replace=False)]; m = s.mean(); h = z95 * s.std(ddof=1) / np.sqrt(n) * np.sqrt(1 - n / N)
            rows.append({'Muestra': i + 1, 'Media': m, 'Mitad': h, 'Resultado': 'Falla' if abs(m - mu) > h else 'Atrapa la media real'})
        sim = pd.DataFrame(rows); fig = px.scatter(sim, x='Media', y='Muestra', error_x='Mitad', color='Resultado', color_discrete_map={'Atrapa la media real': '#0E7C86', 'Falla': '#D64545'})
        fig.add_vline(x=mu, line_dash='dash'); chart(fig)
        cov = (sim.Resultado != 'Falla').mean(); lectura(f'{cov:.0%} de los {k} intervalos atrapó la media real (esperado ≈ 95%). “95% de confianza” habla del método, no de este intervalo en particular.')
        st.subheader('¿Más muestra = más precisión?')
        ns = np.array([30, 60, 100, 200, 400, 800, 1600]); ns = ns[ns < N]
        chart(px.line(pd.DataFrame({'Tamaño de muestra': ns, 'Error estándar': a.std(ddof=1) / np.sqrt(ns) * np.sqrt(1 - ns / N)}), x='Tamaño de muestra', y='Error estándar', markers=True))
        ejemplo('Construyendo el intervalo paso a paso', [f'Corrección finita: √(1 − {n}/{N}) = {np.sqrt(1-n/N):.3f}', f'Error estándar = {a.std(ddof=1):.3f} / √{n} × {np.sqrt(1-n/N):.3f} = {se:.3f}', f'IC 95% = {a.mean():.3f} ± 1,96 × {se:.3f} = [{i95.Inferior:.3f} ; {i95.Superior:.3f}]'])
        concluir(f'Estimamos que el CF medio de los centros está entre {i95.Inferior:.2f} y {i95.Superior:.2f} (95% de confianza). Un intervalo estrecho significa una estimación precisa.')
        error_comun('Decir “hay 95% de probabilidad de que la media esté en este intervalo”. Lo correcto: el método atrapa la media real en el 95% de las repeticiones.')

        return

    # ───────────── FASES 5–10 (requieren modelo) ─────────────
    st.caption(f'Modelo ajustado sobre la misma muestra (n={n}). X = {nm(x)}, Y = {nm(y)}. Asociación entre indicadores, no causalidad.')
    xs, ysn = sample[x].to_numpy(), sample[y].to_numpy()
    if phase == 5:
        descripcion('estudiar si dos variables se mueven juntas (correlación) y resumir esa relación con una recta (regresión lineal simple).', 'una ecuación Ŷ = b₀ + b₁X que permita estimar una variable a partir de otra, y medir qué tan fuerte es la relación entre ambas.', f'relacionamos el CF de {nm(x)} (X) con el de {nm(y)} (Y). La correlación es r = {r.rvalue:.2f} y la recta resultante nos servirá para proyectar escenarios en las fases siguientes.')
        idea(f'Si conozco el CF de {nm(x)}, ¿puedo estimar el de {nm(y)}?',
             'Primero medimos qué tan alineados están (correlación) y luego dibujamos la mejor recta que los resume (regresión).')
        hacer(['**Medir** qué tan alineados están dos meses (correlación r).', '**Dibujar** la mejor recta que los resume.', '**Usar** la recta para estimar un mes a partir del otro.'])
        c, d = st.columns(2); c.metric('Pearson r', f'{r.rvalue:.4f}'); d.metric('Fuerza', fuerza(r.rvalue))
        (st.success if abs(r.rvalue) >= .8 else st.error)('Cumple |r| ≥ 0,80' if abs(r.rvalue) >= .8 else 'No cumple |r| ≥ 0,80: elige otro par en la barra lateral')
        fig = px.scatter(sample, x=x, y=y, opacity=.6); o = np.argsort(xs); fig.add_scatter(x=xs[o], y=pred[o], mode='lines', name='Recta ajustada', line=dict(color='#C0392B')); chart(fig)
        st.latex(r'\hat Y=' + f'{r.intercept:.3f}' + f'{r.slope:+.3f}\\,X')
        lectura(f'Por cada +10 de CF en {nm(x)}, el modelo estima {10*r.slope:+.1f} de CF en {nm(y)}. Si {nm(x)} fuera 0, partiríamos de {r.intercept:.2f}.')
        st.subheader(':material/trending_up: Reto: ajusta la recta tú mismo')
        c, d = st.columns(2); b0 = c.slider('Intercepto (b₀)', -20., 60., 5., .5); b1 = d.slider('Pendiente (b₁)', -1., 3., .5, .01)
        sse_u = float(np.sum((ysn - b0 - b1 * xs) ** 2)); sse_o = float(np.sum(resid ** 2)); g = np.array([xs.min(), xs.max()])
        fig = px.scatter(sample, x=x, y=y, opacity=.4); fig.add_scatter(x=g, y=b0 + b1 * g, mode='lines', name='Tu recta', line=dict(color='#D98A1F')); fig.add_scatter(x=g, y=r.intercept + r.slope * g, mode='lines', name='Mejor recta', line=dict(color='#C0392B', dash='dot')); chart(fig)
        st.metric('Error de tu recta vs. la mejor', f'{sse_u/sse_o:.2f}×', help='Suma de errores al cuadrado. 1,00× = igual de buena que la óptima.')
        lectura('La regresión elige la recta que **minimiza la suma de los errores al cuadrado** (mínimos cuadrados). Intenta acercarte a 1,00×.')
        st.write('**Correlaciones entre los 13 indicadores**'); chart(px.imshow(sample[CF].corr().round(2), text_auto=True, color_continuous_scale='Teal', aspect='auto'))
        formula(r'r=\frac{\sum(x_i-\bar x)(y_i-\bar y)}{\sqrt{\sum(x_i-\bar x)^2\sum(y_i-\bar y)^2}}\qquad \hat Y=b_0+b_1X', {'r': 'correlación: de −1 a +1 (cerca de ±1 = muy alineados)', 'X, Y': f'CF de {nm(x)} (predictora) y CF de {nm(y)} (respuesta)', 'b₁': 'pendiente: cuánto cambia Y por cada +1 de X', 'b₀': 'intercepto: valor de Y cuando X = 0', 'Ŷ': 'valor de Y que estima la recta'})
        ejemplo('Usando la recta con un valor real', [f'Tomamos el CF promedio de {nm(x)}: X = {mx:.2f}', f'Ŷ = {r.intercept:.2f} {r.slope:+.2f} × {mx:.2f} = {r.intercept+r.slope*mx:.2f}', f'Es decir, un centro con ese CF en {nm(x)} tendría alrededor de {r.intercept+r.slope*mx:.2f} en {nm(y)}'])
        concluir(f'Los CF de {nm(x)} y {nm(y)} tienen una relación {fuerza(r.rvalue)} (r = {r.rvalue:.2f}) y se pueden resumir con la recta Ŷ = {r.intercept:.2f} {r.slope:+.2f}X.')
        error_comun('Pensar que correlación significa causa: agosto no “causa” septiembre; ambos reflejan el mismo clima y la misma hidrología.')

        return

    if phase == 6:
        descripcion('revisar si el modelo de regresión es confiable antes de usarlo para predecir. Un modelo que “se ve bien” puede fallar si no cumple sus supuestos.', 'cuánto explica la recta (R²), si la relación es real y no casualidad (p-value) y si los errores se comportan como se espera (residuos).', f'revisamos la recta {nm(x)} → {nm(y)}: R² = {r.rvalue**2:.0%} y p = {r.pvalue:.2g}. Según esta revisión sabremos con qué cautela usar las proyecciones y las probabilidades que vienen.')
        idea('¿Podemos confiar en la recta?',
             'Antes de usar el modelo hay que revisarlo: ¿explica bien? ¿la relación es real? ¿los errores se comportan bien?')
        hacer(['**Medir** cuánto explica la recta (R²).', '**Probar** que la relación no es casualidad (p-value).', '**Revisar** los residuos con el semáforo y los gráficos.'])
        r2 = r.rvalue ** 2; t = r.slope / r.stderr if r.stderr else np.nan
        c, d, e, f = st.columns(4); c.metric('R²', f'{r2:.1%}'); d.metric('p-value', f'{r.pvalue:.2g}'); e.metric('t pendiente', f'{t:.1f}'); f.metric('S_YX', f'{syx:.3f}')
        lectura(f'La recta explica el {r2:.0%} de la variación de {nm(y)}; el {1-r2:.0%} restante depende de otros factores. ' + ('Como p < 0,05 rechazamos H₀ (β₁ = 0): la relación no parece casualidad.' if r.pvalue < .05 else 'No rechazamos H₀: no hay evidencia de relación.'))
        cq = np.polyfit(xs, ysn, 2); r2q = 1 - np.sum((ysn - np.polyval(cq, xs)) ** 2) / np.sum((ysn - ysn.mean()) ** 2)
        rho = stats.spearmanr(pred, np.abs(resid)).statistic; shp = stats.shapiro(resid).pvalue
        lv = lambda ok, mid: 'Cumple' if ok else ('Con reservas' if mid else 'No cumple')
        sem = pd.DataFrame([
            {'Supuesto': 'Linealidad', 'Prueba sencilla': f'Una curva mejora R² en {r2q-r2:.3f}', 'Estado': lv(r2q - r2 < .02, r2q - r2 < .05)},
            {'Supuesto': 'Varianza constante', 'Prueba sencilla': f'Correlación |residuo|–predicción = {rho:.2f}', 'Estado': lv(abs(rho) < .1, abs(rho) < .3)},
            {'Supuesto': 'Normalidad de residuos', 'Prueba sencilla': f'Shapiro-Wilk p = {shp:.2g}', 'Estado': lv(shp > .05, abs(stats.skew(resid)) < 1)}])
        st.subheader(':material/fact_check: Verificación de supuestos'); st.dataframe(sem.style.map(lambda v: {'Cumple': 'background-color:#DCF3E6;color:#14532D', 'Con reservas': 'background-color:#FCEFD2;color:#7A4B0A', 'No cumple': 'background-color:#FBE1DE;color:#8E2B20'}.get(v, ''), subset=['Estado']), hide_index=True)
        st.caption('Cumple, cumple con reservas o no cumple. Pruebas orientativas que acompañan a los gráficos, no los reemplazan.')
        fig = px.scatter(x=pred, y=resid, labels={'x': 'Predicción', 'y': 'Residuo'}, opacity=.6); fig.add_hline(y=0, line_color='#C0392B'); chart(fig)
        lectura('Buen signo: nube sin forma, centrada en 0. Mala señal: curva (no lineal) o embudo (la varianza cambia).')
        c, d = st.columns(2)
        with c: chart(px.histogram(x=resid, labels={'x': 'Residuo'}, title='Histograma de residuos'))
        with d:
            (th, ob), (sl, ic, _) = stats.probplot(resid, dist='norm'); fig = px.scatter(x=th, y=ob, labels={'x': 'Cuantiles normales', 'y': 'Residuos'}, title='Q-Q: ¿siguen la recta?'); fig.add_scatter(x=th, y=ic + sl * th, mode='lines'); chart(fig)
        cuidado('El CF se corta en 100 y muchos centros comparten condado, por lo que los residuos pueden no ser normales ni independientes. Esto limita las pruebas, pero no invalida el uso descriptivo del modelo.')
        formula(r'R^2=1-\frac{SSE}{SST}\qquad t=\frac{b_1}{SE(b_1)}', {'SSE': 'suma de los residuos al cuadrado: lo que la recta NO explica', 'SST': 'variación total de Y alrededor de su media', 'R²': 'porción de la variación de Y que sí explica la recta', 'b₁ / SE(b₁)': 't: cuántos errores estándar está la pendiente lejos de 0', 'p-value': 'si es < 0,05 se rechaza que la pendiente sea 0'})
        ejemplo('R² con tus números', [f'SSE = {np.sum(resid**2):.1f}   (lo que la recta no explica)', f'SST = {np.sum((ysn-ysn.mean())**2):.1f}   (variación total de Y)', f'R² = 1 − {np.sum(resid**2):.1f} / {np.sum((ysn-ysn.mean())**2):.1f} = {r2:.3f} → {r2:.1%}'])
        concluir(f'La recta es útil: explica {r2:.0%} de la variación y la pendiente es significativa. Revisa la tabla de supuestos: si alguno aparece “Con reservas” o “No cumple”, menciónalo como limitación.')
        error_comun('Creer que un R² alto garantiza un modelo perfecto: también hay que mirar los residuos y el contexto.')

        return

    if phase == 7:
        descripcion('imaginar situaciones distintas —optimista, real y pesimista— y ver qué resultado daría el modelo en cada una.', 'el rango de resultados posibles de Y y qué tan sensible es a cambios en X; es una forma de planear ante la incertidumbre.', f'probamos tres valores del CF de {nm(x)} ({fav:.1f}, {mx:.1f} y {adv:.1f}) para ver qué CF de {nm(y)} se esperaría en cada caso.')
        idea('¿Qué CF tendría Y en un buen, un normal y un mal escenario?',
             f'Elegimos tres valores de {nm(x)} y la recta nos dice qué esperar de {nm(y)}.')
        hacer(['**Elegir** tres valores de X: bueno, normal y malo.', '**Reemplazarlos** en la recta para obtener Ŷ.', '**Comparar** qué tan distintos son los resultados.'])
        for col, (_, s) in zip(st.columns(3), sc.iterrows()):
            col.metric(s.Escenario, f'Ŷ = {s["Y predicha"]:.2f}', f'X = {s.X:.2f}', delta_color='off')
        st.dataframe(sc.round(3), hide_index=True)
        fig = px.scatter(sample, x=x, y=y, opacity=.25); g = np.array([xs.min(), xs.max()]); fig.add_scatter(x=g, y=r.intercept + r.slope * g, mode='lines', name='Recta')
        fig.add_scatter(x=sc.X, y=sc['Y predicha'], mode='markers+text', text=sc.Escenario, textposition='top center', marker=dict(size=14, color=['#2F855A', '#D98A1F', '#C0392B']), name='Escenarios'); chart(fig)
        lectura(f'En el escenario optimista ({nm(x)} = {fav:.2f}) se espera Ŷ = {sc.iloc[0]["Y predicha"]:.2f}; en el pesimista ({adv:.2f}), Ŷ = {sc.iloc[2]["Y predicha"]:.2f}. Menor CF significa menor impacto potencial del agua consumida.')
        if abs(r.rvalue) < .8: cuidado('El par no cumple |r| ≥ 0,80; escenarios solo ilustrativos.')
        download('Descargar escenarios', sc, 'escenarios.csv')
        ejemplo('Calculando cada escenario con la recta', [f'{e.Escenario}: Ŷ = {r.intercept:.2f} {r.slope:+.2f} × {e.X:.2f} = {e["Y predicha"]:.2f}' for _, e in sc.iterrows()])
        concluir(f'La diferencia entre el escenario optimista y el pesimista es de {abs(sc.iloc[2]["Y predicha"]-sc.iloc[0]["Y predicha"]):.1f} puntos de CF: es el margen de riesgo que debe considerar un ingeniero.')
        error_comun('Tomar un escenario como una predicción segura: son “qué pasaría si”, no pronósticos garantizados.')
        return

    if phase == 8:
        descripcion('convertir la incertidumbre en probabilidad. La recta da un valor esperado, pero la realidad se desvía de él; aquí medimos qué tan probable es cada desviación.', 'la probabilidad de que Y supere (o no) un límite que nos preocupa, en cada uno de los tres escenarios.', f'usamos el error típico de la recta (S_YX = {syx:.2f}) y la curva normal para estimar el riesgo de que el CF de {nm(y)} supere un umbral que tú eliges, escenario por escenario.')
        idea('¿Qué tan probable es que el CF real supere (o no) un límite que nos preocupa?',
             'La recta da un valor esperado; la realidad varía alrededor de él. S_YX mide esa variación y la curva normal la convierte en probabilidad.')
        hacer(['**Fijar** un umbral de CF que nos preocupe.', '**Estandarizar** con Z: ¿a cuántos errores típicos está el umbral de lo esperado?', '**Convertir** Z en probabilidad con la curva normal.'])
        threshold = st.number_input('Umbral de CF de respuesta (límite de preocupación)', .1, 100., 10., key='threshold')
        if syx <= 0: st.error('Error residual cero: no aplica.'); return
        sc['Z'] = (threshold - sc['Y predicha']) / syx; sc['P(Y ≤ umbral)'] = stats.norm.cdf(sc.Z); sc['P(Y ≥ umbral)'] = stats.norm.sf(sc.Z)
        formula(r'S_{YX}=\sqrt{\tfrac{\sum e_i^2}{n-2}}\qquad Z=\frac{Y_{umbral}-\hat Y}{S_{YX}}', {'S_YX': 'error típico de la recta: tamaño medio de los residuos', 'eᵢ': 'residuo = Y real − Ŷ predicha', 'Y_umbral': 'límite de CF que nos preocupa', 'Ŷ': 'valor que predice la recta en el escenario', 'Z': 'cuántos errores típicos separan el umbral de lo esperado'})
        s_name = st.radio('Escenario a visualizar', list(sc.Escenario), horizontal=True); s = sc[sc.Escenario == s_name].iloc[0]
        gx = np.linspace(s['Y predicha'] - 4 * syx, s['Y predicha'] + 4 * syx, 300); pdf = stats.norm.pdf(gx, s['Y predicha'], syx); m = gx >= threshold
        fig = go.Figure([go.Scatter(x=gx, y=pdf, mode='lines', name='Distribución esperada'), go.Scatter(x=gx[m], y=pdf[m], fill='tozeroy', name='P(Y ≥ umbral)', line=dict(color='#D64545'))])
        fig.add_vline(x=threshold, line_dash='dash', annotation_text='Umbral'); fig.add_vline(x=s['Y predicha'], line_color='gray', annotation_text='Ŷ'); fig.update_layout(xaxis_title='CF de respuesta'); chart(fig)
        lectura(f'En el escenario {s_name.lower()} esperamos Ŷ = {s["Y predicha"]:.2f}. Z = ({threshold:g} − {s["Y predicha"]:.2f}) / {syx:.2f} = {s.Z:.2f}. Hay **{s["P(Y ≥ umbral)"]:.1%}** de probabilidad de superar el umbral (área roja) y {s["P(Y ≤ umbral)"]:.1%} de quedar por debajo.')
        st.dataframe(sc.round(4), hide_index=True); chart(px.bar(sc, x='Escenario', y=['P(Y ≤ umbral)', 'P(Y ≥ umbral)'], barmode='group'))
        cuidado('Es la probabilidad de Y dado cada X, no de que ese escenario ocurra. Es una aproximación normal exploratoria; puede asignar masa fuera de 0,1–100.')
        download('Descargar probabilidades', sc, 'probabilidades.csv')
        _e = sc.iloc[1]
        ejemplo('Probabilidad del escenario real, paso a paso', [f'Ŷ real = {_e["Y predicha"]:.2f} y S_YX = {syx:.2f}', f'Z = ({threshold:g} − {_e["Y predicha"]:.2f}) / {syx:.2f} = {_e.Z:.2f}', f'P(Y ≥ {threshold:g}) = 1 − Φ({_e.Z:.2f}) = {_e["P(Y ≥ umbral)"]:.1%}'])
        concluir(f'Con umbral {threshold:g}, la probabilidad de superarlo va de {sc["P(Y ≥ umbral)"].min():.1%} a {sc["P(Y ≥ umbral)"].max():.1%} según el escenario: cuanto más desfavorable el escenario, mayor el riesgo.')
        error_comun('Leer la probabilidad como “la probabilidad de que ocurra el escenario”. Es la probabilidad de superar el umbral dado ese valor de X.')

        return

    # Fases 9 y 10
    thr = st.session_state.get('threshold', 10.); i95 = intervals.iloc[0]; r2 = r.rvalue ** 2
    pr = [stats.norm.sf((thr - v) / syx) for v in sc['Y predicha']] if syx > 0 else None
    blocks = {
        '1. Muestral y descriptiva': f'La población tiene {N} centros; la muestra de {n} ({n/N:.1%}) tiene media {a.mean():.3f} frente a {mu:.3f} de la población, por lo que es representativa. La distribución muestra asimetría {a.skew():.2f}: unos pocos centros están en zonas de escasez muy alta.',
        '2. Inferencial': f'La media se estima en {a.mean():.3f} (SE = {se:.3f}); con 95% de confianza está entre {i95.Inferior:.2f} y {i95.Superior:.2f}.',
        '3. Modelo predictivo': f'Ŷ = {r.intercept:.3f} {r.slope:+.3f}X, r = {r.rvalue:.3f}, R² = {r2:.1%}, p = {r.pvalue:.2g}. Útil para estimar un mes a partir de otro; limitada por el tope de 100, la repetición de condados y la no independencia de errores.',
        '4. Decisional': (f'Con umbral CF = {thr:g}, la probabilidad de superarlo es {pr[0]:.1%} (optimista), {pr[1]:.1%} (real) y {pr[2]:.1%} (pesimista). ' if pr else '') +
                         'Se recomienda evaluar la disponibilidad hídrica local y estacional antes de planificar la refrigeración, y complementar con consumo real y tecnología de enfriamiento. El CF no mide consumo de IA.'}
    if phase == 9:
        descripcion('reunir los hallazgos de todas las fases y traducirlos en ideas claras y en decisiones.', 'responder la pregunta del estudio, decir hasta dónde llegan los resultados y qué recomendaciones se derivan de ellos.', 'queremos responder: ¿cómo varían las condiciones de estrés hídrico según la ubicación de los centros de datos y qué podemos estimar y decidir con estadística?')
        idea('¿Qué aprendimos y qué debería hacer un ingeniero con esto?', 'Las conclusiones responden a la pregunta del estudio, no repiten números.')
        hacer(['**Resumir** lo que vimos en la muestra.', '**Explicar** lo que se estimó y qué tan seguro es.', '**Evaluar** hasta dónde sirve el modelo.', '**Recomendar** qué hacer con ese conocimiento.'], 'Cuatro conclusiones, una historia')
        for k, v in blocks.items():
            with st.container(border=True): st.markdown(f'**{k}**'); st.write(v)
        st.subheader('Limitaciones que debes mencionar')
        for t in ['El CF mide disponibilidad regional, no litros consumidos.', 'Centros del mismo condado comparten indicadores: no son totalmente independientes.', 'Correlación no es causalidad.', 'El CF está truncado a [0,1; 100].', 'Las probabilidades son aproximaciones normales exploratorias.']: st.markdown(f'- {t}')
        concluir('Una buena conclusión responde la pregunta del estudio: la escasez de agua depende de dónde y cuándo; la estadística permite cuantificarla, pero no reemplaza medir el consumo real.')
        error_comun('Repetir tablas y números sin decir qué significan para una decisión de ingeniería.')
        return
