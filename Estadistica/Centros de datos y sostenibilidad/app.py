from pathlib import Path
import pandas as pd
import numpy as np
import streamlit as st
import plotly.express as px
from fases import render
from didactica import estilo,hero,idea,lectura,glosario,hacer,concluir,ruta,descripcion,PALETA

st.set_page_config(page_title='Agua y centros de datos', page_icon=':material/water_drop:', layout='wide')
M=dict(zip('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(),'Enero Febrero Marzo Abril Mayo Junio Julio Agosto Septiembre Octubre Noviembre Diciembre'.split()))
CF=['Annual average CF',*M]
G={'Name':'Nombre de la instalación','Address':'Dirección física','Zipcode':'Código postal (identificador)','County':'Condado','City':'Ciudad','State':'Estado','eGRID':'Subregión eléctrica; no mide consumo eléctrico'}
D={**G,CF[0]:'Factor anual publicado; no necesariamente la media de los doce meses',**{k:f'Factor hídrico del condado en {v.lower()}' for k,v in M.items()}}
def valid(s): return s.ge(.1)&s.le(100)
def fmt(n): return f'{n:,.0f}'.replace(',','.')
def explain(v):
    if pd.isna(v) or not .1<=v<=100: return 'Sin dato válido'
    if v==100: return 'Límite superior del modelo'
    if v==1: return 'Referencia nacional'
    return f'{v:.4g} veces la referencia ('+('menor' if v<1 else 'mayor')+')'
def clean(raw,base,cols,flags):
    out=base.copy(); audit=[]; removed=[]
    for label,enabled,rule in [('Duplicados exactos',flags[0],lambda d:raw.loc[d.index].duplicated()),('Indicadores faltantes o no numéricos',flags[1],lambda d:d[cols].isna().any(axis=1)),('CF fuera de 0,1–100',flags[2],lambda d:(d[cols].notna() & ~valid(d[cols])).any(axis=1))]:
        mask=rule(out); n=int(mask.sum()); audit.append({'Procedimiento':label,'Detectados en etapa':n,'Excluidos':n if enabled else 0})
        if enabled:
            removed.append(raw.loc[out.index[mask]].assign(Motivo=label)); out=out.loc[~mask].copy()
    return out,pd.DataFrame(audit),pd.concat(removed) if removed else raw.iloc[:0].assign(Motivo='')
def chart(fig):
    fig.update_layout(template='plotly_white',colorway=PALETA,font=dict(family='Inter, Segoe UI, sans-serif',size=13,color='#1F2A37'),margin=dict(l=15,r=15,t=50,b=15),height=360,paper_bgcolor='rgba(0,0,0,0)',plot_bgcolor='rgba(0,0,0,0)',title=dict(font=dict(size=15,color='#0B2545')),legend=dict(orientation='h',yanchor='bottom',y=1.02,x=0,title=None),xaxis=dict(gridcolor='#E8EDF3',zerolinecolor='#D5DCE4'),yaxis=dict(gridcolor='#E8EDF3',zerolinecolor='#D5DCE4'))
    st.plotly_chart(fig,width='stretch',config={'displayModeBar':False})
def download(label,df,name): st.download_button(label,df.to_csv(index=False).encode('utf-8-sig'),name,'text/csv',icon=':material/download:')
estilo()
hero('Centros de datos y sostenibilidad','El desafío del agua en la era de la inteligencia artificial','Estadística Especial · IS692 · Proyecto integrador')
steps=['1 · Entender el estudio','2 · Explorar los datos','3 · Simular el impacto','4 · Limpiar la base','5 · Validar y descargar','Fase 2 · Muestreo','Fase 3 · Descriptiva','Fase 4 · Inferencia','Fase 5 · Regresión','Fase 6 · Diagnóstico','Fase 7 · Escenarios','Fase 8 · Probabilidades','Fase 9 · Conclusiones']
with st.sidebar:
    st.header('Ruta del proyecto')
    if 'page' not in st.session_state: st.session_state.page=steps[0]
    page=st.radio('Ir a una sección',steps,key='page')
    glosario()
    upload=st.file_uploader('Cargar CSV propio',type='csv')
    demo=st.checkbox('Usar base original incluida',value=True)
    st.caption('El archivo original nunca se modifica.')
try:
    source=upload if upload is not None else Path(__file__).parent/'datos_originales.csv' if demo else None
    if source is None: st.info('Carga el CSV desde el menú lateral.'); st.stop()
    raw=pd.read_csv(source,dtype={'Zipcode':'string'}); raw.columns=raw.columns.str.strip().str.replace(r'\s+',' ',regex=True)
    if not set(CF+['Name','State']).issubset(raw.columns): raise ValueError('Faltan columnas del archivo principal de centros de datos.')
    if raw.empty: raise ValueError('El archivo está vacío.')
except Exception as e: st.error(f'No se pudo cargar: {e}'); st.stop()
base=raw.copy()
for c in CF: base[c]=pd.to_numeric(base[c],errors='coerce').replace([np.inf,-np.inf],np.nan)
with st.sidebar:
    st.divider(); st.subheader('Reglas de limpieza')
    flags=[st.checkbox('Quitar duplicados',True),st.checkbox('Excluir CF faltantes',True),st.checkbox('Excluir CF fuera de rango',True)]
    cols=st.multiselect('Indicadores obligatorios',CF,default=CF,format_func=lambda c:M.get(c,'CF anual'))
    if not cols: st.warning('Selecciona al menos un indicador.'); st.stop()
    st.caption('Los CF = 100 se conservan. IQR solo identifica valores extremos.')
out,audit,removed=clean(raw,base,cols,flags)
st.caption(f'Archivo activo: {upload.name if upload is not None else "Base original del estudio"}')
st.progress((steps.index(page)+1)/len(steps),text=f'Paso {steps.index(page)+1} de {len(steps)}'); ruta(max(0,steps.index(page)-4))
a,b,c,d=st.columns(4); a.metric('Filas originales',fmt(len(raw))); b.metric('Columnas',len(raw.columns)); c.metric('Filas conservadas',fmt(len(out)),delta=len(out)-len(raw)); d.metric('Conservación',f'{len(out)/len(raw):.2%}')

def choose(data,key):
    if data.empty: st.warning('No hay registros disponibles.'); return None
    states=sorted(data.State.dropna().astype(str).unique()); state=st.selectbox('Estado',['Todos',*states],key=key+'state'); sub=data if state=='Todos' else data[data.State.astype(str)==state]
    i=st.selectbox('Centro de datos',sub.index,format_func=lambda i:f"{sub.loc[i,'Name']} · {sub.loc[i].get('City','')} · fila {i+1}",key=key+'center'); return sub.loc[i]

if page==steps[0]:
    st.header('¿Qué estamos estudiando?'); descripcion('entender el problema y las variables antes de calcular cualquier cosa: qué se mide, de dónde vienen los datos y qué significa cada columna.', 'qué es el CF, cuál es la pregunta del estudio y qué podemos (y no podemos) afirmar con esta base.', f'estudiamos {fmt(len(raw))} registros de centros de datos de EE. UU. y el estrés hídrico de su ubicación (modelo AWARE-US). No medimos litros consumidos.'); idea('¿Dónde conviene que esté un centro de datos si el agua es un recurso escaso?','El estudio mide cuánta escasez de agua hay en el lugar donde está cada centro. No mide litros consumidos.'); st.write('La ubicación de los centros de datos y el impacto potencial de consumir agua allí. No medimos litros reales ni consumo exclusivo de IA.')
    hacer(['**Entender** qué es el CF y por qué importa dónde se usa el agua.', '**Jugar** con un factor para ver su efecto.', '**Conocer** cada columna de la base.'],'Antes de calcular, hay que entender')
    st.subheader('Entiende el CF en segundos'); st.write('CF significa factor de caracterización. AWARE-US compara la disponibilidad hídrica restante con una referencia nacional.')
    v=st.select_slider('Elige un factor',options=[.1,.2,.5,1,2,5,10,20,50,100],value=1)
    a,b=st.columns(2); a.metric('Factor CF',v); b.metric('100 litros hipotéticos ajustados',f'{100*v:g} L eq.'); st.info(explain(v))
    chart(px.bar(x=['Referencia','Factor elegido'],y=[1,v],labels={'x':'Condición','y':'Factor CF'},log_y=True))
    with st.expander('¿Cómo se calcula?'):
        st.latex(r'CF_{i,j}=AMD_{US}/AMD_{i,j}'); st.write('Expresión conceptual: AMD es disponibilidad menos demanda según el modelo; i es el condado y j el mes. El modelo limita el factor entre 0,1 y 100.')
        st.latex(r'W_{SA}=W\times CF'); st.write('El volumen ajustado es un equivalente de impacto, no agua adicional consumida.')
    st.subheader('Qué significa cada columna'); selected=st.selectbox('Consulta una columna',raw.columns,format_func=lambda x:f'{x} — {M.get(x,D.get(x,""))}')
    st.write(D.get(selected,'Descripción no documentada')); st.write('Tipo estadístico: '+('Cuantitativa continua' if selected in CF else 'Cualitativa nominal' if selected in G else 'Por confirmar')); st.write('Ejemplos reales:',raw[selected].dropna().drop_duplicates().head(5).tolist())
    if selected in CF: st.info('1 = referencia; 0,5 = mitad; 10 = diez veces; 100 = límite superior. No son porcentajes ni litros.')
    dictionary=pd.DataFrame([{'Columna':k,'Significado':D.get(k,'Por confirmar'),'Tipo': 'Cuantitativa continua' if k in CF else 'Cualitativa nominal' if k in G else 'Por confirmar','Faltantes':int(raw[k].isna().sum())} for k in raw]); st.dataframe(dictionary,hide_index=True); download('Descargar diccionario',dictionary,'diccionario_variables.csv')
    st.markdown('[Estudio científico](https://doi.org/10.1145/3744255.3811726) · [Datos OSF](https://osf.io/dv6s3/) · [Modelo AWARE](https://wulca-waterlca.org/what-is-aware/)'); st.caption('Pendiente: método exacto de agregación anual y significado del código −1.')
    concluir('El CF es un factor relativo de escasez de agua, no litros consumidos: 1 es la referencia nacional y 100 el límite del modelo.')
elif page==steps[1]:
    st.header('Explora un centro de datos real'); descripcion('mirar los datos reales de cerca, de uno en uno y en conjunto, para familiarizarse con ellos.', 'patrones simples: cómo cambia el CF a lo largo del año y cuántos centros están en el máximo del modelo.', 'revisamos el CF mensual de centros concretos y el panorama de toda la base, que es la materia prima de las fases siguientes.'); idea('¿Cambia la escasez de agua según el mes?','Elige un centro y observa su CF mes a mes: la línea punteada es la referencia nacional (1).'); data=base if st.radio('Datos',['Originales','Depurados'],horizontal=True)=='Originales' else out
    row=choose(data,'explore')
    if row is not None:
        st.write(' · '.join(str(row.get(k,'')) for k in ['City','County','State','eGRID'])); st.metric('CF anual publicado',f'{row[CF[0]]:.4g}' if valid(pd.Series([row[CF[0]]])).iloc[0] else 'No válido')
        t=pd.DataFrame({'Mes':list(M.values()),'CF':[row[k] for k in M]}); t['Interpretación']=t.CF.map(explain); fig=px.line(t.assign(CF=t.CF.where(valid(t.CF))),x='Mes',y='CF',markers=True); fig.add_hline(y=1,line_dash='dash'); chart(fig); st.dataframe(t,hide_index=True)
    hacer(['**Elegir** un centro real.', '**Ver** su CF mes a mes frente a la referencia (línea punteada).', '**Comparar** con el panorama de todos los registros.'])
    st.subheader('Panorama de todos los registros'); values=data[list(M)].where(valid(data[list(M)])); summary=pd.DataFrame({'Mes':list(M.values()),'CF promedio':values.mean().values,'CF = 100':values.eq(100).sum().values,'Válidos':values.count().values}); metric=st.radio('Qué visualizar',['CF promedio','CF = 100'],horizontal=True); chart(px.bar(summary,x='Mes',y=metric,hover_data=['Válidos'])); st.caption('Se excluyen factores inválidos del gráfico. Cada fila representa un registro, no un condado independiente.'); st.dataframe(summary,hide_index=True)
    with st.expander('Consultar tabla de datos'): st.dataframe(data)
    concluir('La escasez de agua cambia de un mes a otro y de un lugar a otro, por eso importa dónde y cuándo se usa el agua.')
elif page==steps[2]:
    st.header('¿Qué pasa si consumimos la misma agua en dos meses?'); descripcion('un ejercicio hipotético para sentir por qué importa el mes y el lugar donde se usa el agua.', 'cómo cambia el impacto ajustado cuando el mismo volumen se usa con CF distintos.', 'multiplicamos litros hipotéticos por el CF de dos meses. No es un dato medido: es una ayuda para entender el CF.'); idea('¿El mismo consumo pesa igual en febrero que en agosto?','Multiplicamos litros hipotéticos por el CF de cada mes para ver el impacto ajustado.'); st.info('Simulación hipotética: el CSV no mide consumo físico.')
    hacer(['**Elegir** un centro y dos meses.', '**Fijar** unos litros hipotéticos.', '**Comparar** el impacto ajustado de cada mes.'])
    candidates=base.loc[valid(base[list(M)]).any(axis=1)]; row=choose(candidates,'sim')
    if row is not None:
        available=[k for k in M if .1<=row[k]<=100]; a,b=st.columns(2); m1=a.selectbox('Mes A',available,index=available.index('Feb') if 'Feb' in available else 0,format_func=M.get); m2=b.selectbox('Mes B',available,index=available.index('Aug') if 'Aug' in available else len(available)-1,format_func=M.get); w=st.number_input('Litros hipotéticos en cada mes',min_value=0.,value=1000.,step=100.); x,y=row[m1],row[m2]; a.metric(f'{M[m1]} · CF {x:.4g}',f'{w*x:,.2f} L eq.'); b.metric(f'{M[m2]} · CF {y:.4g}',f'{w*y:,.2f} L eq.'); st.write(f'{w:g} × {x:.5g} = {w*x:,.2f} | {w:g} × {y:.5g} = {w*y:,.2f}'); chart(px.bar(x=['A · '+M[m1],'B · '+M[m2]],y=[w*x,w*y],labels={'x':'Mes','y':'Litros equivalentes'}));
        if w>0: st.success(f'El impacto ajustado B equivale a {y/x:.2f} veces el de A. El volumen físico es idéntico.')
    concluir('El mismo volumen de agua tiene un impacto distinto según el CF del mes; el volumen físico no cambia, el impacto ajustado sí.')
elif page==steps[3]:
    st.header('Limpieza paso a paso'); descripcion('preparar la base: detectar y excluir los registros con errores claros para que los cálculos sean confiables.', 'qué filas no sirven (duplicadas, sin dato o con CF fuera de 0,1–100) y cuántas quedan.', f'de {fmt(len(raw))} registros originales conservamos {fmt(len(out))} con las reglas actuales; el CF = 100 es válido y se conserva.'); idea('¿Qué filas de la base no sirven y por qué?','Quitamos duplicados, faltantes y CF fuera de 0,1–100. Detectar un valor extremo no significa eliminarlo.'); st.write('Activa o desactiva las reglas del menú lateral para ver los cambios inmediatamente.')
    hacer(['**Detectar** duplicados, faltantes y valores fuera de rango.', '**Decidir** qué excluir con las reglas del menú lateral.', '**Comparar** la base antes y después.'])
    st.dataframe(audit,hide_index=True); chart(px.bar(audit,x='Procedimiento',y=['Detectados en etapa','Excluidos'],barmode='group')); st.caption('Las reglas se aplican en orden; ninguna fila se cuenta dos veces como excluida.')
    st.subheader('¿Qué problemas tiene el archivo original?'); missing=base.isna().sum().rename_axis('Columna').reset_index(name='Faltantes'); chart(px.bar(missing,x='Columna',y='Faltantes'))
    with st.expander('Ver filas excluidas y motivo'): st.dataframe(removed)
    st.subheader('Valores extremos: detectar no significa eliminar'); k=st.selectbox('Indicador',CF,index=8,format_func=lambda k:M.get(k,'CF anual')); s=out[k].where(valid(out[k])).dropna();
    if not s.empty:
        q1,q3=s.quantile([.25,.75]); iqr=q3-q1; lo,hi=q1-1.5*iqr,q3+1.5*iqr; mask=(s<lo)|(s>hi); a,b,c=st.columns(3); a.metric('Q1',f'{q1:.3f}'); b.metric('Q3',f'{q3:.3f}'); c.metric('Atípicos IQR',int(mask.sum())); chart(px.box(s.to_frame('CF'),y='CF',points='outliers')); st.write(f'IQR = {iqr:.3f}; límites: {lo:.3f} a {hi:.3f}.'); st.info('CF = 100 es válido. Los extremos no se eliminan automáticamente. −1 está fuera de rango; su significado exacto sigue pendiente.');
        with st.expander('Ver candidatos atípicos'): st.dataframe(out.loc[s.index[mask]])
    st.subheader('Antes y después'); chart(px.bar(x=['Original','Depurada'],y=[len(raw),len(out)],labels={'x':'Base','y':'Registros'})); comparison=pd.DataFrame({'Mes':list(M.values()),'Original (CF válidos)':base[list(M)].where(valid(base[list(M)])).mean().values,'Depurada (CF válidos)':out[list(M)].where(valid(out[list(M)])).mean().values}); chart(px.line(comparison,x='Mes',y=list(comparison.columns[1:]),markers=True)); st.caption('Los promedios comparan únicamente CF dentro del rango válido.')
    concluir('Limpiar no es borrar lo raro: se excluyen solo errores claros (duplicados, faltantes y CF fuera de rango). CF = 100 es válido y se conserva.')
elif page==steps[4]:
    st.header('¿Está lista la base?'); descripcion('el control de calidad final antes de empezar el análisis estadístico.', 'confirmar que hay al menos 500 registros válidos, como exige la guía, y dejar la base lista para descargar.', f'tenemos {fmt(len(out))} registros depurados; esta es la población de la que saldrá la muestra.'); idea('¿Tenemos suficientes datos buenos para el análisis?','Verificamos que haya al menos 500 registros válidos antes de continuar.'); pending=int((~valid(out[cols])).any(axis=1).sum()); profiles=len(out[CF].drop_duplicates());
    if len(out)>=500: st.success(f'Cumple el mínimo cuantitativo: {fmt(len(out))} registros.')
    else: st.error('No cumple el mínimo de 500 registros.')
    st.write(f'Filas con CF obligatorios inválidos o faltantes: {pending}. Perfiles hídricos distintos: {profiles}.'); st.warning('Los centros pueden compartir indicadores regionales. El número de filas no garantiza independencia estadística.')
    pair=out[['Aug','Sep']].where(valid(out[['Aug','Sep']])).dropna(); r=pair.Aug.corr(pair.Sep); st.metric('Pearson agosto–septiembre (exploratorio)',f'{r:.4f}'); st.caption(f'Calculado con {len(pair)} pares válidos; no demuestra causalidad ni valida la regresión.')
    st.dataframe(out); download('Descargar base depurada',out,'centros_datos_limpio.csv'); download('Descargar auditoría',audit,'auditoria.csv'); download('Descargar filas excluidas',removed,'registros_excluidos.csv')
    st.write('Fuente científica: OSF. Alcance: centros registrados en el archivo, no toda la IA ni todos los centros del país.')
    concluir('Si hay más de 500 registros válidos, la base cumple el requisito y podemos pasar al muestreo. Recuerda: varios centros comparten condado y no son totalmente independientes.')
else:
    render(page,steps,out,CF,M,valid,chart,download)
if steps.index(page)<len(steps)-1:
    def advance(): st.session_state.page=steps[steps.index(st.session_state.page)+1]
    st.button('Continuar al siguiente paso',on_click=advance,type='primary',icon=':material/arrow_forward:')