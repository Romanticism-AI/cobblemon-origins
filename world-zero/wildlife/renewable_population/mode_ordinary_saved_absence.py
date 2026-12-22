"""Exact V2 ordinary native-flush + stopped-export review; no signer or world mutation."""
from dataclasses import dataclass
from capture_generation_scope import CaptureStageScope,ORDINARY
from saved_absence import SavedAbsenceAuthority,SnapshotInput,KIND
DOMAIN='ORIGINS-STAGE33-MODE-ORDINARY-NATIVE-SAVE-FLUSH-V2'
MANIFEST='ORIGINS-STAGE33-MODE-ORDINARY-STOPPED-WORLD-EXPORT-V2'
@dataclass(frozen=True)
class OrdinaryRetirement:
    outcome:object
    snapshot:SnapshotInput
class ModeOrdinarySavedAbsenceAuthority(SavedAbsenceAuthority):
    _scope_type=CaptureStageScope
    _domain=DOMAIN
    _manifest=MANIFEST
    def __init__(self,flush_key,snapshot_key):
        if not all(type(k) is bytes and len(k)==32 and any(k) for k in (flush_key,snapshot_key)):
            raise ValueError('nonzero exact flush and independent snapshot keys required')
        super().__init__(flush_key,snapshot_key)
    @property
    def keys(self):return (self._flush,self._snapshot)
    def review(self,kind,scope,expected,opaque):
        if kind!=KIND or type(expected) is not dict or expected.get('mode')!=ORDINARY or any(expected.get(k) is not None for k in ('capture_actor','capture_session','ball_reservation')):
            return None
        return super().review(kind,scope,expected,opaque)
