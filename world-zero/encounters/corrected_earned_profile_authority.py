"""Read-only latest corrected earned profile from actual shared XP/reward
settlements. The historical file digest is issuance evidence, not assumed
equal to a later autosave. A stale prior valid receipt cannot re-admit a build.
No profile writer, origin bypass, or key issuance."""
import json
from selected_hunt_xp import SelectedHuntXP,SAVED as XP_SAVED
from selected_guardian_rewards import SelectedRewards
from selected_scope_migration import ScopeMigration,SAVED as MIGRATION_SAVED,PERMIT as MIGRATION_PERMIT,OLD as MIGRATION_OLD
from native_stage33_rewards import RECEIPT as REWARD_SAVED
from native_stage33_scheduler import signed,need,native_id,hashid,ticks
from corrected_owner_fence import CorrectedOwnerFenceJournal,Plan,canonical

class CorrectedEarnedProfileAuthority:
 def __init__(self,journal,shared,xp,rewards,migration,legacy_off):
  need(type(shared)is CorrectedOwnerFenceJournal and type(xp)is SelectedHuntXP and xp.corrected and xp.shared is shared and xp.j is journal and (rewards is None or type(rewards)is SelectedRewards and rewards.corrected and rewards.shared is shared and rewards.journal is journal) and (migration is None or type(migration)is ScopeMigration and migration.corrected and migration.shared is shared and migration.journal is journal) and callable(legacy_off),'actual same corrected profile journals required')
  self.j,self.shared,self.xp,self.rewards,self.migration,self.legacy_off=journal,shared,xp,rewards,migration,legacy_off
 def legacy_talent_writer_off(self,m):return self.legacy_off(m) is True
 def _latest(self,owner):
  self.shared._cache_head_verify()
  row=self.shared.db.execute("SELECT plan FROM owner_operation WHERE owner=? AND lane IN ('XP','DUNGEON_REWARD') AND state='settled' ORDER BY revision DESC LIMIT 1",(owner,)).fetchone()
  if row is None:return None
  v=json.loads(row[0]);v.pop('schema');p=Plan(**v);self.shared._scope(p);need(canonical(p.body())==row[0],'changed latest profile operation');self.shared._cache_verify(p)
  q=self.shared.release_permit(p);need(q is not None,'missing released latest profile');return p,json.loads(q.payload)
 def current_selected_profile_matches(self,v):
  """Only accepts independently signed actual native current fields whose
  latest durable mutation is still original; combines exact profile SHA with
  native scope, realm, role, level and revision, never score-only."""
  try:
   now=ticks(v['observed']);owner=native_id(v['actor']);need(v['scope']==self.j.scope and hashid(v['playerFileSha']) and hashid(v['nativeProfileSha']),'wrong actual profile scope')
   latest=self._latest(owner);need(latest is not None,'no earned corrected profile')
   p,release=latest;need(release['phase']=='SETTLED' and release['tick']<=now,'future earned profile')
   phase=v['phase']
   if phase=='HUNT_XP':
    need(p.lane=='XP','latest XP is not selected hunt');r=self.xp._row(p);m=json.loads(r[2]);need(r[5]=='settled','no durable selected hunt')
    receipt=signed(r[6],r[7],self.xp.keys['receipt'],XP_SAVED);s=self.xp._receipt(p,r[6],r[7],now);need(self.xp.durable_matches(s),'damaged selected hunt receipt')
    expected=(m['afterRevision'],m['xp'],m['level'],m['role'],m['realm'])
   elif phase=='DUNGEON_REWARD':
    need(p.lane=='DUNGEON_REWARD' and self.rewards is not None,'latest reward authority absent');r=self.rewards._row(p);m=json.loads(r[1]);need(r[2]=='settled','no durable selected reward')
    receipt=signed(r[3],r[4],self.rewards.keys['receipt'],REWARD_SAVED);s=self.rewards._settlement(p,r[3],r[4],now);need(self.rewards.durable_matches(s) and self.rewards.current_profile_matches(v),'damaged selected dungeon receipt')
    expected=(m['afterRevision'],m['xp'],m['level'],m['role'],m['realm'])
   elif phase=='SCOPE_MIGRATION':
    need(p.lane=='DUNGEON_REWARD' and self.migration is not None,'latest migration authority absent');r=self.migration._row(p);need(r[7]=='settled','no durable selected migration')
    receipt=signed(r[8],r[9],self.migration.keys['receipt'],MIGRATION_SAVED);m=signed(r[0],r[1],self.migration.keys['permit'],MIGRATION_PERMIT);s=self.migration._receipt(p,r[8],r[9],now)
    # Scope migration permit retains original realm and selected milestone lineage.
    old=signed(r[3],r[4],self.migration.keys['old'],MIGRATION_OLD);realm=old['realm'].lower();need(self.migration.durable_matches(s) and self.migration.current_profile_matches(dict(v,realm=realm,revision=v['profileRevision'],level=v['characterLevel'],milestones=receipt['milestones'],migrationProofSha=p.intent),now),'damaged selected migration receipt')
    expected=(receipt['profileRevision'],receipt['xp'],receipt['level'],receipt['role'],realm)
   else:return False
   return s.receipt==release['receipt'] and s.plan==p and s.settled_tick==release['tick'] and receipt['afterProfileSha']==v['nativeProfileSha'] and expected==(v['profileRevision'],v['xp'],v['characterLevel'],v['role'],v['realm'].lower()) and self._latest(owner)==latest
  except (ValueError,KeyError,TypeError,AttributeError):return False
