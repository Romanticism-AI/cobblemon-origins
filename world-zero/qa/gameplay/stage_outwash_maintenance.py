"""Stage exact OFF survey and original Outwash on an unplayed reviewed-six copy."""
import sys
from pathlib import Path
from zipfile import ZipFile
from stage_cistern_outwash import stage, WORLD, pinned
OVERLAY='f94315a7a9e52ba582120a6ae47fed1486dc7a30f6f4acf289bef45a0e9ddacf'
PACK='ORIGINS-Outwash-Maintenance-Survey-OFF.zip'

def build(dry,field,overlay,dest):
    raw=pinned(overlay.read_bytes(),OVERLAY)
    stage(dry,field,dest)
    (dest/WORLD/'datapacks'/PACK).write_bytes(raw)

if __name__=='__main__': build(*map(Path,sys.argv[1:]))
