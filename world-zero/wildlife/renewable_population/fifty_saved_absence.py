"""Separate stage33 native flush and stopped-export authority; no signer."""
from saved_absence import SavedAbsenceAuthority
from fifty_scope import FiftyScope
DOMAIN='ORIGINS-FIFTY-NATIVE-SAVE-FLUSH-V1'
MANIFEST='ORIGINS-FIFTY-STAGE33-STOPPED-WORLD-EXPORT-V1'
class FiftySavedAbsenceAuthority(SavedAbsenceAuthority):
    _scope_type=FiftyScope
    _domain=DOMAIN
    _manifest=MANIFEST
    def __init__(self,flush_key,snapshot_key):
        super().__init__(flush_key,snapshot_key)
    def independent_of(self,*keys):
        return self._flush not in keys and self._snapshot not in keys
