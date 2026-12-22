"""Read-only exact 43-provider source review selected geometry, never activation."""
from pathlib import Path
from zipfile import ZipFile
from io import BytesIO
import sys
WORLD=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(WORLD/p) for p in ('','economy','runtime')]
from corrected_owner_fence import PITH,WOODLAND,GEOMETRY,PACKSET,canonical,need
from stage33_cook_paid import Book as CookBook,PINS as COOK,h
from stage33_food_nodes import Book as FoodBook,EXPANSION
from stage33_alchemy_paid import Book as AlchemyBook,PINS as ALCHEMY
class CorrectedSources:
 def __init__(self,stage,terrain,provider_container):
  need(stage in GEOMETRY and type(terrain) is bytes and h(terrain)==GEOMETRY[stage] and type(provider_container) is bytes,'exact selected corrected terrain')
  with ZipFile(BytesIO(provider_container)) as z:
   pref='REVIEW_ONLY/Providers/';names=[n for n in z.namelist() if n.startswith(pref) and n.endswith('.zip')];need(len(names)==43 and len(set(names))==43 and all(Path(n).name==n[len(pref):] for n in names),'exact corrected 43 provider roster')
   packs={Path(n).name:z.read(n) for n in names}
  pins={k:h(v) for k,v in packs.items()};need(h(canonical(pins))==PACKSET,'exact selected corrected provider bytes, not historical archive or replacement')
  self.stage=stage;self.geometry=GEOMETRY[stage];self.packset=PACKSET;self.identity=h(canonical(dict(schema='origins/corrected-profession-sources/1',stage=stage,geometry=self.geometry,packset=PACKSET)))
  self.cook=CookBook({p[0]:packs[p[0]] for p in COOK.values()})
  food={p[0]:packs[p[0]] for p in COOK.values()};food['ORIGINS-Regional-Cook-Expansion-OFF.zip']=packs['ORIGINS-Regional-Cook-Expansion-OFF.zip'];self.food=FoodBook(food)
  self.alchemy=AlchemyBook({p[0]:packs[p[0]] for p in ALCHEMY.values()})
  self.pins=pins
