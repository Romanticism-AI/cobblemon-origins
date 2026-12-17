"""Decode the bounded freshly exported NBT without loading a game."""
import gzip
from io import BytesIO
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'platform'))
from save_evidence import NBT

def read_level(raw,archive,packs):
    with gzip.GzipFile(fileobj=BytesIO(raw)) as f:
        data=f.read(4_194_305)
    if len(data)>4_194_304:raise ValueError('Oversized level metadata')
    doc=NBT(data).root()['Data']
    if (tuple(doc['Spawn'+k] for k in 'XYZ')!=tuple(archive) or doc['DataVersion']!=3955 or doc['GameType']!=2
            or doc['allowCommands']!=0 or 'Player' in doc
            or doc['DataPacks']!={'Enabled':['vanilla',*('file/'+p for p in packs)],'Disabled':[]}):
        raise ValueError('Unexpected fresh Adventure metadata')
