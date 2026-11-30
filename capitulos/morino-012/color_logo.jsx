// Aplica lila solo a MORINO en el mismo cuadro editable que el resto del logo.
function colorLogoMorino(layer, item) {
    var s = stringIDToTypeID;
    var ref = new ActionReference();
    ref.putIdentifier(s('layer'), layer.id);
    var data = executeActionGet(ref).getObjectValue(s('textKey'));
    if (data.getString(s('textKey')).indexOf('MORINO-SAN NO') !== 0)
        throw new Error('Texto inesperado en el logo de Morino.');
    var input = data.getList(s('textStyleRange')), output = new ActionList();
    function tramo(desde, hasta, original, lila) {
        if (hasta <= desde) return;
        var rango = new ActionDescriptor(), estilo = new ActionDescriptor();
        estilo.fromStream(original.toStream());
        if (lila) {
            var rgb = new ActionDescriptor();
            rgb.putDouble(s('red'), item.acento_logo_rgb[0]);
            rgb.putDouble(s('green'), item.acento_logo_rgb[1]);
            rgb.putDouble(s('blue'), item.acento_logo_rgb[2]);
            estilo.putObject(s('color'), s('RGBColor'), rgb);
        }
        rango.putInteger(s('from'), desde);
        rango.putInteger(s('to'), hasta);
        rango.putObject(s('textStyle'), s('textStyle'), estilo);
        output.putObject(s('textStyleRange'), rango);
    }
    for (var i = 0; i < input.count; i++) {
        var row = input.getObjectValue(i), a = row.getInteger(s('from')), b = row.getInteger(s('to'));
        var base = row.getObjectValue(s('textStyle'));
        tramo(a, Math.min(b, 6), base, true);
        tramo(Math.max(a, 6), b, base, false);
    }
    data.putList(s('textStyleRange'), output);
    var action = new ActionDescriptor(), target = new ActionReference();
    target.putIdentifier(s('textLayer'), layer.id);
    action.putReference(s('null'), target);
    action.putObject(s('to'), s('textLayer'), data);
    executeAction(s('set'), action, DialogModes.NO);
}
