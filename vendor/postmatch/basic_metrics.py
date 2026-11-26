"""Per-match metrics exposed in Studio, limited to six selected columns."""
CATALOG = [dict(key=k,label=n,unit='',aggregate='sum',group='Básicas') for k,n in [
 ('Score','Puntos'),('Goals','Goles'),('Assists','Asistencias'),('Shots','Tiros'),
 ('Saves','Salvadas'),('Touches','Toques de balón'),('CarTouches','Contactos entre coches'),
 ('Demos','Demoliciones hechas'),('DemosReceived','Demoliciones recibidas'),
 ('BoostUsed','Turbo usado'),('BoostCollected','Turbo recogido'),
 ('BoostingTime','Tiempo usando turbo'),('BoostZeroTime','Tiempo sin turbo')]]
for metric in CATALOG:
    if metric['key'] in ('BoostingTime', 'BoostZeroTime'):
        metric['unit'] = 's'

DEFAULT_METRICS = ['Score','Goals','Assists','Shots','Saves','BoostUsed']
def normalize_metrics(selected):
    keys = {m['key'] for m in CATALOG}
    if not isinstance(selected,list) or not 1 <= len(selected) <= 6 or len(set(selected)) != len(selected) or any(k not in keys for k in selected):
        raise ValueError('Elige entre 1 y 6 estadísticas, sin repetir.')
    return list(selected)
