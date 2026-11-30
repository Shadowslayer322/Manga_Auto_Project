function put(file, value) {
    var staging = new File(file.fsName + '.tmp');
    staging.encoding = 'UTF-8';
    if (!staging.open('w')) throw new Error('No se pudo escribir ' + file.fsName);
    staging.write(value);
    staging.close();
    if (!staging.rename(file.name)) throw new Error('No se pudo publicar ' + file.fsName);
}

function read(file) {
    if (!file.exists || !file.open('r')) return '';
    var value = file.read();
    file.close();
    return value.replace(/^\uFEFF/, '').replace(/\s+$/, '');
}

function selectMask(doc, path) {
    var mask = app.open(new File(path));
    var alpha;
    try {
        if (mask.mode !== DocumentMode.RGB) mask.changeMode(ChangeMode.RGB);
        alpha = mask.channels[0].duplicate(doc);
    } finally {
        mask.close(SaveOptions.DONOTSAVECHANGES);
    }
    app.activeDocument = doc;
    try {
        doc.activeChannels = doc.componentChannels;
        doc.selection.load(alpha, SelectionType.REPLACE, false);
    } finally {
        alpha.remove();
    }
}

function boundLayer(doc, layer, mask, core, label) {
    var group = doc.layerSets.add();
    group.name = 'LIMPIEZA_GENERATIVA_' + label;
    layer.name = 'Generacion_' + label;
    layer.move(group, ElementPlacement.INSIDE);
    doc.activeLayer = group;
    selectMask(doc, core);
    var selection = doc.selection.bounds, bounds = layer.bounds;
    for (var i = 0; i < 4; i++) {
        var missing = (bounds[i].as('px') - selection[i].as('px')) * (i < 2 ? 1 : -1);
        if (missing > 2) throw new Error('La capa generada no cubre el trazo completo: ' + label);
    }
    if (core !== mask) selectMask(doc, mask);
    var c = charIDToTypeID;
    var descriptor = new ActionDescriptor();
    var reference = new ActionReference();
    descriptor.putClass(c('Nw  '), c('Chnl'));
    reference.putEnumerated(c('Chnl'), c('Chnl'), c('Msk '));
    descriptor.putReference(c('At  '), reference);
    descriptor.putEnumerated(c('Usng'), c('UsrM'), c('RvlS'));
    executeAction(c('Mk  '), descriptor, DialogModes.NO);
    doc.selection.deselect();
}

function savePsd(doc, file, page) {
    var output = new File(file);
    if (output.exists) throw new Error('El PSD de destino ya existe: ' + output.name);
    var options = new PhotoshopSaveOptions();
    options.layers = true;
    options.embedColorProfile = true;
    var marker = new File(config.saving);
    put(marker, page.status);
    try {
        // Save As changes the open tab to point at the editable PSD.
        doc.saveAs(output, options, false, Extension.LOWERCASE);
    } finally {
        marker.remove();
    }
}

function clean(page, whiteMask, count, doc) {
    var previousDocument = app.documents.length > 0 ? app.activeDocument : null;
    try {
        app.activeDocument = doc;
        if (doc.mode !== DocumentMode.RGB) doc.changeMode(ChangeMode.RGB);
        var base = doc.activeLayer;
        base.name = 'ORIGINAL';
        if (whiteMask) {
            var brush = doc.artLayers.add();
            brush.name = 'LIMPIEZA_BLANCO';
            doc.activeLayer = brush;
            selectMask(doc, page.white);
            var white = new SolidColor();
            white.rgb.hexValue = 'FFFFFF';
            doc.selection.fill(white, ColorBlendMode.NORMAL, 100, false);
            doc.selection.deselect();
        }

        var blackMask = new File(new File(page.white).parent.fsName + '/pincel_negro.png');
        if (blackMask.exists) {
            var blackLayer = doc.artLayers.add();
            blackLayer.name = 'LIMPIEZA_NEGRO';
            selectMask(doc, blackMask.fsName);
            var black = new SolidColor();
            black.rgb.hexValue = '000000';
            doc.selection.fill(black, ColorBlendMode.NORMAL, 100, false);
            doc.selection.deselect();
        }
        if (count > 0) {
            if (config.whiteOnly) {
                savePsd(doc, page.partial, page);
                put(new File(page.status), 'parcial\nRelleno generativo omitido en modo solo blanco.');
                return;
            }
            var problems = [];
            for (var index = 1; index <= count; index++) {
                if (new File(config.cancel).exists) {
                    problems.push('Cancelado antes del texto ' + index + '.');
                    break;
                }
                var label = 'texto_' + ('000' + index).slice(-Math.max(4, String(index).length));
                var directory = page.exterior_dir + '/';
                var filename = label + '.png';
                var mask = directory + filename;
                var context = new File(directory + 'contexto_' + filename);
                var blend = new File(directory + 'difuminado_' + filename);
                put(new File(page.progress + '/' + label), 'en_proceso');
                var before = doc.activeHistoryState;
                try {
                    doc.activeLayer = base;
                    selectMask(doc, context.exists ? context.fsName : mask);
                    var layerCount = doc.layers.length;
                    app.doAction(config.action, config.actionSet);
                    var result = doc.activeLayer;
                    if (doc.layers.length !== layerCount + 1 || result.id === base.id) {
                        throw new Error('La accion no produjo una unica capa generativa independiente.');
                    }
                    boundLayer(doc, result, blend.exists ? blend.fsName : mask, mask, label);
                } catch (error) {
                    doc.activeHistoryState = before;
                    doc.selection.deselect();
                    problems.push(label + ': ' + error.message);
                }
            }
            if (problems.length) {
                savePsd(doc, page.partial, page);
                put(new File(page.status), 'parcial\n' + problems.join('\n'));
                return;
            }
        }
        savePsd(doc, page.out, page);
        put(new File(page.status), 'completo');
    } catch (error) {
        put(new File(page.status), 'error\n' + error.message);
    } finally {
        if (previousDocument) {
            try { app.activeDocument = previousDocument; } catch (ignored) {}
        }
    }
}

(function () {
    var version = parseInt(app.version, 10);
    if (isNaN(version) || version < config.minPhotoshopMajor) {
        put(new File(config.finished), 'error\nSe necesita Photoshop 2025 (26.x) o posterior. Respondio la version ' + app.version + '.');
        return;
    }
    var dialogs = app.displayDialogs;
    var units = app.preferences.rulerUnits;
    var remain = config.pages.length;
    var done = {};
    var documents = {};
    try {
        app.displayDialogs = DialogModes.NO;
        app.preferences.rulerUnits = Units.PIXELS;
        put(new File(config.started), app.version);
        while (remain > 0 && !new File(config.cancel).exists) {
            var worked = false;
            var allOpened = true;
            var former = app.documents.length ? app.activeDocument : null;
            for (var i = 0; i < config.pages.length; i++) {
                var toOpen = config.pages[i];
                if (done[i] || documents[i]) continue;
                if (read(new File(toOpen.input_ready)) !== '1') {
                    allOpened = false;
                    continue;
                }
                try {
                    documents[i] = app.open(new File(toOpen.input));
                } catch (error) {
                    put(new File(toOpen.status), 'error\n' + error.message);
                    done[i] = true;
                    remain--;
                }
                worked = true;
            }
            if (former) {
                try { app.activeDocument = former; } catch (ignored) {}
            }
            if (config.inPageOrder && !allOpened) {
                $.sleep(120);
                continue;
            }
            for (i = 0; i < config.pages.length; i++) {
                if (done[i] || new File(config.cancel).exists) continue;
                var page = config.pages[i];
                var flags = read(new File(page.ready));
                if (flags === 'omitir' && documents[i]) {
                    put(new File(page.status), 'omitido');
                } else if (documents[i] && /^[01],\d+$/.test(flags)) {
                    var ticket = flags.split(',');
                    clean(page, ticket[0] === '1', Number(ticket[1]), documents[i]);
                } else {
                    if (config.inPageOrder) break;
                    continue;
                }
                done[i] = true;
                remain--;
                worked = true;
            }
            if (!worked) $.sleep(120);
        }
        put(new File(config.finished), remain === 0 ? 'completo' : 'cancelado');
    } catch (error) {
        put(new File(config.finished), 'error\n' + error.message);
    } finally {
        app.displayDialogs = dialogs;
        app.preferences.rulerUnits = units;
    }
})();
