package origins.partybond.root;
import java.util.*;
import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.api.pokemon.PokemonSpecies;
import com.cobblemon.mod.common.pokemon.Pokemon;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import origins.nativeproof.CorrectedCaptureActorGate;
import origins.qa.lifecycle.CorrectedNativeOwnerFence;
import origins.qa.lifecycle.CorrectedOwnerPermit;

/** Original native selected root/affinity, never caller-constructed species or role.
 * Current preview and narrowly frozen craft/gear proof are distinct. */
public final class CorrectedSignatureAffinityWitness{
 private final CorrectedRootBondEligibility source;private final CorrectedRootBondEligibility.Verified verified;private final class_3218 world;private final class_3222 actor;private final int tick;
 private final RetainedSeat seat;private final CorrectedNativeOwnerFence.WriteToken write;private final java.util.function.BooleanSupplier retained;
 private CorrectedSignatureAffinityWitness(CorrectedRootBondEligibility s,CorrectedRootBondEligibility.Verified v,class_3218 w,class_3222 p,int t,RetainedSeat seat,CorrectedNativeOwnerFence.WriteToken write,java.util.function.BooleanSupplier retained){source=s;verified=v;world=w;actor=p;tick=t;this.seat=seat;this.write=write;this.retained=retained;}
 static CorrectedSignatureAffinityWitness observe(CorrectedRootBondEligibility source,class_3218 w,class_3222 p,int t){
  if(source==null||w==null||p==null||w.method_8503().method_3780()!=t)return null;var a=source.exact(t);var b=source.exact(t);
  return a!=null&&b!=null&&a.sameLoadout(b)&&b.actor()==p&&b.world()==w&&b.tick()==t?new CorrectedSignatureAffinityWitness(source,b,w,p,t,null,null,null):null;
 }
 /** Opaque pre-freeze snapshot tied to the one exact owner plan and original
  * native saved-clock freeze installation. No retained token itself can
  * mint such a snapshot, nor can a restarted coordinator recover one. */
 public static final class RetainedSeat{
  private final CorrectedCombatBondCompositionUnit unit;private final CorrectedSignatureAffinityWitness preview;private final CorrectedOwnerPermit.Plan plan;private final long installed;private final Object handler,primary,secondary;
  private RetainedSeat(CorrectedCombatBondCompositionUnit unit,CorrectedSignatureAffinityWitness preview,CorrectedOwnerPermit.Plan plan){
   this.unit=unit;this.preview=preview;this.plan=plan;installed=preview.world.method_8510();handler=preview.actor.field_13987;var mon=(Pokemon)preview.verified.originalOwned().pokemon();primary=mon.getPrimaryType();secondary=mon.getSecondaryType();
  }
  boolean exact(CorrectedCombatBondCompositionUnit u,CorrectedOwnerPermit.Plan p,class_3218 w,class_3222 a){return u==unit&&plan.equals(p)&&preview.world==w&&preview.actor==a&&a.field_13987==handler;}
  long installed(){return installed;}
  private boolean nativeRoot(CorrectedCaptureActorGate.Profile profile){
   if(profile==null||profile.nativeProfile()==null)return false;var a=preview.actor;var old=preview.verified.originalAdmission();var read=preview.verified.originalOwned();var q=profile.nativeProfile();var o=old.profile();
   if(profile.admittedSession()!=old.session()||profile.life()!=old.life()||profile.combatProfile()!=old.combatProfile()||profile.room()!=old.room()||!q.account().equals(o.account())||q.role()!=o.role()||q.level()!=o.level()||q.xp()!=o.xp()||q.profileRevision()!=o.profileRevision()||q.talentRevision()!=o.talentRevision()||!q.nativeProfileSha().equals(o.nativeProfileSha())||q.originOnly()!=o.originOnly()||!q.choices().equals(o.choices())||!q.correctedSelected()||!("SIGNATURE_CRAFT".equals(plan.lane())?q.signatureOnly():q.gearOnly()))return false;
   var party=Cobblemon.INSTANCE.getStorage().getParty(a);if(party==null||party!=read.party()||!a.method_5667().equals(party.getPlayerUUID()))return false;Pokemon mon=null;
   for(int i=0;i<6;i++){var candidate=party.get(i);if(candidate!=null&&read.pokemonId().equals(candidate.getUuid())){if(mon!=null)return false;mon=candidate;}}
   if(mon==null||mon!=read.pokemon()||mon.getCurrentHealth()<=0||mon.isBattleClone()||mon.isUncatchable()||!mon.isPlayerOwned()||!a.method_5667().equals(mon.getOwnerUUID())||mon.getSpecies()==null||mon.getForm()==null||PokemonSpecies.getByIdentifier(mon.getSpecies().getResourceIdentifier())!=mon.getSpecies()||!read.species().equals(mon.getSpecies().getResourceIdentifier().toString())||mon.getForm()!=mon.getSpecies().getStandardForm()||mon.getForm().getSpecies()!=mon.getSpecies()||mon.getPreEvolution()!=null||mon.getSpecies().getPreEvolution()!=null||mon.getForm().getPreEvolution()!=null||!Objects.equals(primary,mon.getPrimaryType())||!Objects.equals(secondary,mon.getSecondaryType()))return false;
   return preview.verified.nativeAffinity()!=null&&a.field_13987==handler;
  }
 }
 static RetainedSeat reserve(CorrectedCombatBondCompositionUnit u,CorrectedSignatureAffinityWitness preview,CorrectedOwnerPermit.Plan plan){
  if(u==null||preview==null||preview.seat!=null||plan==null||!preview.current(preview.world,preview.actor,preview.tick)||!Set.of("GEAR","SIGNATURE_CRAFT").contains(plan.lane())||!plan.owner().equals(preview.actor.method_5667())||preview.actor.method_45163()==null||!plan.session().equals(preview.actor.method_45163().comp_1085())||preview.world.method_8510()<plan.observed()||preview.world.method_8510()>plan.expires()||!"HUNTER".equals(preview.role())||!("F028".equals(preview.family())&&preview.level()>=3||"F075".equals(preview.family())&&preview.level()>=7))return null;
  return new RetainedSeat(u,preview,plan);
 }
 static CorrectedSignatureAffinityWitness retained(RetainedSeat seat,CorrectedNativeOwnerFence.WriteToken write,class_3218 w,class_3222 p,int t,java.util.function.Supplier<CorrectedCaptureActorGate.Profile> profiles,java.util.function.BooleanSupplier valid){
  if(seat==null||write==null||profiles==null||valid==null)return null;
  java.util.function.BooleanSupplier check=()->{try{if(!valid.getAsBoolean())return false;var a=profiles.get();var b=profiles.get();return a!=null&&b!=null&&a.nativeProfile().sameLoadout(b.nativeProfile())&&seat.nativeRoot(a)&&seat.nativeRoot(b)&&valid.getAsBoolean();}catch(RuntimeException|LinkageError denied){return false;}};
  return check.getAsBoolean()?new CorrectedSignatureAffinityWitness(seat.preview.source,seat.preview.verified,w,p,t,seat,write,check):null;
 }
 public String family(){return verified.family();}public String species(){return verified.species();}public String role(){return verified.role().name();}public UUID specimen(){return verified.specimen();}public int level(){return verified.level();}public String nativeProfileSha(){return verified.profileSha();}public long profileRevision(){return verified.profileRevision();}
 public boolean current(class_3218 w,class_3222 p,int t){if(w!=world||p!=actor||t!=tick||w==null||w.method_8503().method_3780()!=t)return false;if(retained!=null)return retained.getAsBoolean();var again=source.exact(t);return again!=null&&again.actor()==p&&again.world()==w&&again.tick()==t&&verified.sameLoadout(again);}
 /** Compare an earlier actual pre-freeze preview with a fresh current one.
  * Original selected lease/activation and native objects cannot be replaced
  * by a different root, even if the player switches away and back. This is
  * recognition only, not a retained or frozen proof. */
 public boolean sameOriginalForReservation(CorrectedSignatureAffinityWitness fresh){
  return fresh!=null&&seat==null&&write==null&&fresh.seat==null&&fresh.write==null&&source==fresh.source&&world==fresh.world&&actor==fresh.actor&&fresh.tick>=tick&&verified.sameLoadout(fresh.verified)&&fresh.current(fresh.world,fresh.actor,fresh.tick);
 }
 public boolean same(CorrectedSignatureAffinityWitness x){return x!=null&&source==x.source&&world==x.world&&actor==x.actor&&tick==x.tick&&seat==x.seat&&write==x.write&&verified.sameLoadout(x.verified);}
}
