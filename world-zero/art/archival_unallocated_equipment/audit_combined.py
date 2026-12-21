"""Independent visual coverage of the baseline plus unallocated draft references.
The strict baseline retains its 103 matches and three missing; this report does not
promote the three archival pieces to current names, resolved slots, or equipment.
"""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import json,sys
from export_review import export
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from verify_signature_sources import verify,require

def audit(catalog,source=HERE/'source.json'):
    baseline=verify(catalog)
    with TemporaryDirectory() as t:
        out=Path(t)/'review';export(source,catalog,out)
        draft=json.loads((out/'Proof.json').read_text())
    new={(x['family'],x['name']) for x in draft['items']}
    require(new==set(baseline['unmatched']) and len(new)==3,'unallocated draft mismatch')
    require(all(r['slot'] is None for r in draft['items']) and draft['mountAuthorized'] is False,'unallocated slot authority changed')
    return {
      'schema':'origins/combined-signature-visual-reference-audit/1',
      'families':baseline['families'],'namedRows':baseline['namedPieces'],
      'baselineSourceCandidateRows':baseline['candidateRows'],
      'baselineUnmatchedRows':baseline['unmatched'],
      'separateArchivalDraftVisualRows':len(new),
      'namedRowsWithAnyVisualSourceOrSeparateArchivalDraft':baseline['candidateRows']+len(new),
      'resolvedSlotCountChanges':draft['signedResolvedSlotCountChanges'],
      'nativeClientApproval':False,'equipmentActivation':False,
      'warning':'Visual breadth only; draft archival names/status/slots are unresolved. Baseline verifier is unchanged.',
      'draftVisualRows':draft['items'],
    }

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('catalog',type=Path);p.add_argument('out',type=Path)
    a=p.parse_args();a.out.write_text(json.dumps(audit(a.catalog),indent=2)+'\n')
