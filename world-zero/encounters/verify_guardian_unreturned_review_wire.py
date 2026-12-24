"""Export actual detached Python review bytes for the native Java verifier.
No native install, authenticated participant, retirement or reward claim.
"""
import json,sys,unittest
from pathlib import Path
from unittest.mock import patch
from test_selected_guardian_unreturned_review import Test,key
from selected_guardian_unreturned_review import GuardianUnreturnedReview,DOMAIN
from selected_guardian_journal import signed,digest

def main(dest):
    r=[];original=GuardianUnreturnedReview.issue
    def record(self,*args):
        raw,tag=original(self,*args);fields=signed(raw,tag,key(88),DOMAIN);site=self.j._row(fields['run'],fields['issued'])[0]['site']
        r.append(dict(raw=raw.hex(),tag=tag,site=site,fields=fields));return raw,tag
    suite=unittest.TestSuite(Test(n) for n in ('test_terminal_only_review_no_release','test_capstone_without_egg_receipt_deadline','test_capstone_with_egg_receipt_deadline'))
    with patch.object(GuardianUnreturnedReview,'issue',record):
        result=unittest.TextTestRunner(verbosity=2).run(suite)
    if not result.wasSuccessful() or len(r)!=3:raise SystemExit('exact three detached review wires required')
    with Path(dest).open('x') as f:json.dump(dict(key=key(88).hex(),pin=digest(key(88)),reviews=r),f,sort_keys=True)
if __name__=='__main__':main(sys.argv[1])
