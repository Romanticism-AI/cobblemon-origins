"""Render a short GitHub Actions summary from the two owned test receipts."""
import argparse
import json
from pathlib import Path
import re


def receipt(path, schema):
    try:
        data = json.loads(path.read_text())
    except (OSError, ValueError):
        return {}
    if isinstance(data, dict) and data.get('schema') == schema:
        return data
    return {}


def result(valid, flag):
    if flag is True:
        return 'PASS'
    if flag is False:
        return 'FAIL'
    return 'Sin recibo válido' if not valid else 'No comprobado'


def summary(vanilla, fabric):
    rows = []
    keys = vanilla.get('checks', {})
    if not isinstance(keys, dict):
        keys = {}
    for key, label, flag in [
        ('Stillwing Sanctuary', 'Articuno: hogar, reaparición y reconexión', 'persistedOnReconnect'),
        ('Stormlee Sanctuary', 'Zapdos: hogar y reconexión', 'persistedOnReconnect'),
        ('Emberwell Sanctuary', 'Moltres: hogar y reconexión', 'persistedOnReconnect'),
        ('professionTalent', 'Stillwing: extracción, reparación y talento', 'paidService'),
        ('stormfernMastery', 'Stormlee: fibra y fabricación', 'insufficientStockDenied'),
        ('blackglassMastery', 'Emberwell: cobre y fabricación de calidades mixtas', 'mixedGradeFitting'),
        ('frostpineContention', 'Frostpine: dos clientes y regeneración del recurso', 'secondHarvestExclusive'),
        ('iceglassOptics', 'Iceglass: observación y alineación de las lentes', None),
        ('gantryWalk', 'Cinder Survey Gantry: caminata de ida y vuelta', None),
        ('cinderlineWalk', 'Cinderline Quarry: acceso y vuelta desde Survey Cut', None),
    ]:
        case = keys.get(key)
        passed = None
        if isinstance(case, dict):
            if flag:
                passed = case.get(flag)
            elif key == 'iceglassOptics':
                passed = case.get('realIceglassOpticsStage') == 2
            elif key == 'cinderlineWalk':
                passed = (case.get('teleportsOrCorrectionsDuringWalk') == 0
                          and case.get('horizontalSpan', 0) >= 30 and len(case.get('legs', [])) == 2
                          and all(leg.get('confirmedByServer') is True for leg in case['legs']))
            else:
                passed = case.get('teleportsDuringWalk') == 0 and len(case.get('legs', [])) == 2
        rows.append((label, result(bool(vanilla), passed)))
    vhash = vanilla.get('sourceZipSha256', '')
    fhash = fabric.get('sourceZipSha256', '')
    match = isinstance(vhash, str) and re.fullmatch('[a-f0-9]{64}', vhash) and vhash == fhash
    rows.append(('Ensayo Vanilla de principio a fin', result(bool(vanilla), vanilla.get('passes'))))
    rows.append(('Listener de Reedglass en Fabric; cero jugadores', result(bool(fabric), fabric.get('passes'))))
    rows.append(('Ambos ensayos usaron el mismo ZIP de origen', 'PASS' if match else 'No comprobado'))
    rows += [('Autenticación Microsoft y batalla real de Cobblemon', 'No comprobado'),
             ('Bond completo, reparto de botín y victoria de mazmorra', 'No comprobado')]
    return ('## ORIGINS: evidencia automática de juego\n\n'
            '| Comprobación | Estado |\n|---|---|\n'
            + ''.join(f'| {label} | {state} |\n' for label, state in rows)
            + '\nVanilla usa bots sin cuenta, aislados en loopback. Fabric conserva autenticación '
              'y no simula una sesión. Estos resultados no certifican toda la alfa.\n')


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('vanilla', type=Path)
    p.add_argument('fabric', type=Path)
    a = p.parse_args()
    print(summary(receipt(a.vanilla, 'origins/vanilla-bot-gameplay/1'),
                  receipt(a.fabric, 'origins/headless-reedglass-no-client/1')))
