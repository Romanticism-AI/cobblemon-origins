"""Summarize only native cooperative receipts tied to the approved source archive."""
from argparse import ArgumentParser
import json
from pathlib import Path

from reviewed_rehearsal import PIN_FILE

# Filename on the owned runner, expected focused scope, required evidence key.
CASES={
  'fulgar':('Fulgar: dos jugadores, rótulos y retirada','fulgar-grounding-only','fulgarGrounding'),
  'archive-borders':('Threshold Archive: las tres fronteras a pie','archive-border-parity-only','archiveBorderParity'),
  'folded-slate':('Folded Slate: cruce natural en ambos sentidos','folded-slate-border-only','foldedSlateBorder'),
  'stillwing-workbench':('Stillwing: capacidad, pago y reparación','stillwing-workbench-only','stillwingWorkbench'),
  'whiteout':('Whiteout: dos lectores y acuerdo con plazo','whiteout-local-articuno-survey-no-dungeon-authority','whiteoutPair'),
  'cinderline':('Cinderline: dos pistas y salidas distintas','cinderline-lost-survey-only','cinderlineLostReturn'),
  'blackglass':('Blackglass: dos caras y una reserva','blackglass-alias-only','blackglassAliasContention'),
  'meltwater':('Meltwater: agua, dos cañas y dueño de la boya','frostpine-wet-rod-only','frostpineRodBaseline'),
  'bite':('Meltwater: picada natural y recogida vacía','frostpine-wet-bite-only','frostpineNaturalBite'),
  'meltwater-marker':('Meltwater: burbujas y aviso en la orilla','frostpine-wet-marker-only','frostpineSurfaceMarker'),
  'priest-aid':('Priest: curación voluntaria','priest-ally-aid-only','priestAllyAid'),
  'rogue-sidestep':('Rogue: pasos laterales y obstrucciones','rogue-sidestep-only','rogueSidestep'),
  'guard-talents':('Warrior: diferencias de las ramas A/B','front-guard-talents-only','frontGuardTalents'),
  'profile-restart':('Hogar, clase y talento tras reinicio','profile-restart-only','cleanProfileRestart'),
}


def safe_json(path):
    try:
        return json.loads(path.read_text())
    except (ValueError,OSError):
        return {}


def decision(receipt,archive_hash,scope,check):
    if not receipt:
        return 'NO EJECUTADO'
    if (not isinstance(receipt,dict) or receipt.get('schema')!='origins/vanilla-bot-gameplay/1'
            or receipt.get('sourceZipSha256')!=archive_hash or receipt.get('scope')!=scope
            or receipt.get('microsoftAuthenticated') is not False
            or receipt.get('cobblemonLoaded') is not False):
        return 'RECIBO EXCLUIDO'
    if receipt.get('passes') is False:
        return 'FAIL'
    if (receipt.get('passes') is not True or receipt.get('cleanStop') is not True
            or not isinstance(receipt.get('checks'),dict)
            or not isinstance(receipt['checks'].get(check),dict) or not receipt['checks'][check]):
        return 'RECIBO INCOMPLETO'
    return 'PASS'


def report(approved,work,cases):
    rows=['## ORIGINS · pruebas cooperativas exactas','', '| Escenario | Resultado |','|---|---|']
    review=safe_json(approved)
    plans=json.loads(PIN_FILE.read_text())
    edition=review.get('reviewed') if isinstance(review,dict) else None
    sha=review.get('archive_sha256') if isinstance(review,dict) else None
    matched=(edition in plans and plans[edition]['archive_sha256']==sha)
    for case in cases:
        label,scope,key=CASES[case]
        event=safe_json(work/f'origins-coop-{case}-proof.json') if matched else None
        rows.append(f'| {label} | {decision(event,sha,scope,key)} |')
    rows+=['',
           f'Fuente de esta ejecución: `{sha}`.' if matched else
           'Ninguna de las copias revisadas coincidió o llegó a prepararse.',
           'Solo clientes de protocolo en Vanilla aislado. Ni autenticación Microsoft, ni combate Cobblemon, ni calidad gráfica están certificados por estos resultados.']
    return '\n'.join(rows)+'\n'


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('fixture_receipt',type=Path)
    p.add_argument('outcomes',type=Path)
    p.add_argument('cases',choices=CASES,nargs='+')
    a=p.parse_args()
    print(report(a.fixture_receipt,a.outcomes,a.cases),end='')
