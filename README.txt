Análisis de relación entre clasificación y resultado en la Fórmula 1.

--------------------------------------------------------------------------------------------------------------------
El trabajo se realizó en python mezclando código SQL.

Las librerías usadas fueron.
- Pandas
- duckDB
- numpy
- fastf1
- matplotlib

La base de datos principal fue obtenida de Kaggle
Adicionalmente se utilizaron datos de la librería de fastF1 para calcular los días de lluvia.
El análisis se realizó tomando en cuenta las temporadas 2021 a 2025.
--------------------------------------------------------------------------------------------------------------------

Objetivos:

- Calcular la relación directa entre clasificación y resultado utilizando el coeficiente de correlación de Pearson.
- Analizar la variabilidad de las posiciones utilizando grupos o zonas para reducir el ruido y los pequeños cambios.
- poder filtrar tanto por clima como por tipo de circuito y ver como cambia con condiciones normales.


Metodología:
- Para el primer análisis se tomó la base de datos, se filtró a los años correspondientes.
- La base original contaba con errores tales como celdas vacías o sin sentido. Así que se limpiaron y corrigieron los datos. Para el registro, los autos que salieron desde los pits se les asignó el numero 21 para la salida y los pilotos que no terminaron se les asignó el numero 0 para la llegada. Además se creó una tabla que distinguía entre circuito callejero y circuito tradicional.
- Como la base de kaggle no contaba con información de lluvia, se creó una función de python que contaba la cantidad de vueltas que se hacían con neumático de seco y neumático de lluvia (intermedios + full wet) por piloto y luego promediaba. Si ese promedio superaba el 30%, esa carrera era considerada de lluvia. Además, si los neumáticos intermedios eran mas usados que los full wet, se consideraba lluvia tipo 1 y si los full wet eran los mas utilizados, lluvia tipo 2.
- Teniendo los datos limpios se realizo la cuenta del coeficiente de correlación de Pearson. Este coeficiente se utiliza para medir la relación lineal entre dos variables. Va de 1 (las variables están proporcionalmente relacionadas) a -1 (las variables están inversamente relacionadas) pasando por el 0 (no relación). En este análisis un coeficiente de 1 indica una carrera sumamente predecible donde la posición de llegada es la misma que la de largada.
- La idea del segundo análisis fue mas general. Al separar en zonas se redujo el ruido proveniente de cambios mínimos en la parrilla. Las 4 zonas (alta, media-alta, media-baja, baja) se componen de 5 posiciones cada una. Un cambio de zona equivale a un cambio mas significativo. Se entiende que esto trae el problema en los bordes de las zonas, ya que un solo cambio en los bordes ya es tomado como un cambio de zona. Sin embargo para evitar complejidades innecesarias se opto por seguir con este modelo. 
- Este análisis permite ver que tanto movimiento "significativo" hubo en la carrera. Para terminar el análisis, se calculó el coeficiente de correlación de Pearson para obtener mas información.
- Por ultimo, todos los datos y tablas se exportaron a Power BI donde se preparó un dashboard interactivo con la posibilidad de filtrar en tiempo real por tipo de clima y tipo de circuito. Además se realizó una pestaña donde se evalúa la variación de posiciones por carrera. Esto es mediante la resta de la posición de largada y la de llegada. Para resumir estos datos se aplicó la mediana ya que los accidentes, al ser considerados 0, podían generar datos atípicos y correr el promedio.