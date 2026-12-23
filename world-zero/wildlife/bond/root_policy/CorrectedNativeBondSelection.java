package origins.partybond.root;

import java.util.*;
import com.cobblemon.mod.common.Cobblemon;
import com.cobblemon.mod.common.pokemon.Pokemon;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.PrivateCombatInputScheduler.*;

/** OFF native original-command party selection, scoped to the current authenticated connection.
 * Cap/element assignment is reproducible; the active lease itself is deliberately not a persisted receipt.
 */
final class CorrectedNativeBondSelection {
 interface Profile { CorrectedCombatBondCompositionUnit.Binding current(class_3218 w,class_3222 p,int t); }
 enum Result{REFUSED,UNCHANGED,CHANGED}
 private record Lease(Object session,Object life,int role,UUID specimen,Object party,Pokemon pokemon,RootBondPolicy.Entry root,CorrectedBondDeck.Affinity affinity,Object bond,Object activation){}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final Object connection;private final RootBondPolicy roots;private final CorrectedBondDeck deck;private final Profile profile;
 private PrivateNativeCombatInputGate gate;private Lease lease;private boolean retired;
 CorrectedNativeBondSelection(MinecraftServer s,class_3218 w,class_3222 p,RootBondPolicy roots,CorrectedBondDeck deck,Profile profile){server=Objects.requireNonNull(s);world=Objects.requireNonNull(w);actor=Objects.requireNonNull(p);connection=p.field_13987;this.roots=Objects.requireNonNull(roots);this.deck=Objects.requireNonNull(deck);this.profile=Objects.requireNonNull(profile);}
 private boolean live(int t){return !retired&&server.method_18854()&&server.method_3780()==t&&world.method_8503()==server&&actor.method_37908()==world&&actor.field_13987==connection&&connection!=null&&actor.field_13987.method_32311()==actor&&actor.method_5805()&&!actor.method_31481()&&server.method_3760().method_14602(actor.method_5667())==actor;}
 boolean bind(PrivateNativeCombatInputGate g,int t){if(!live(t)||gate!=null||g==null||!g.boundTo(server,world,actor))return false;gate=g;return true;}
 private CorrectedCombatBondCompositionUnit.Binding currentProfile(int t){if(!live(t)||gate==null||!gate.boundTo(server,world,actor))return null;var b=profile.current(world,actor,t);return b!=null&&b.same(b)&&b.profile().correctedSelected()&&b.profile().account().equals(actor.method_5667())&&b.profile().current(server,world,actor,b.session(),b.life(),b.combatProfile(),b.room(),t)&&b.same(profile.current(world,actor,t))?b:null;}
 private RootBondPolicy.Entry eligible(RootBondPolicy.Read read,CorrectedCombatBondCompositionUnit.Binding b,int t){
  if(read==null||b==null||read.session()!=b.session()||read.tick()!=t||!(read.pokemon() instanceof Pokemon p)||p.getCurrentHealth()<=0)return null;
  var e=roots.entries().get(read.species());return CorrectedRootBondEligibility.motif(CorrectedRootBondEligibility.role(b.profile().role()),e)?e:null;
 }
 Result select(int slot,int t){
  if(slot<0||slot>=6)return Result.REFUSED;
  try{var b=currentProfile(t);if(b==null)return Result.REFUSED;
   var party=Cobblemon.INSTANCE.getStorage().getParty(actor);var nativePokemon=party==null?null:party.get(slot);
   if(nativePokemon==null||!actor.method_5667().equals(party.getPlayerUUID()))return Result.REFUSED;
   var id=nativePokemon.getUuid();var first=gate.selectionOwned(id,t);var root=eligible(first,b,t);
   if(root==null||first.party()!=party||first.pokemon()!=nativePokemon)return Result.REFUSED;
   var a=deck.derive(actor.method_5667(),root.family(),id,nativePokemon.getPrimaryType(),nativePokemon.getSecondaryType());
   var now=gate.selectionOwned(id,t);if(a==null||!first.same(now)||party.get(slot)!=nativePokemon||!b.same(currentProfile(t)))return Result.REFUSED;
   var old=lease;if(old!=null&&old.specimen.equals(id)&&old.pokemon==nativePokemon&&admission(t)!=null)return Result.UNCHANGED;
   lease=new Lease(b.session(),b.life(),b.profile().role(),id,party,nativePokemon,root,a,new Object(),new Object());
   return admission(t)!=null?Result.CHANGED:Result.REFUSED;
  }catch(RuntimeException|LinkageError denied){lease=null;return Result.REFUSED;}
 }
 Result clear(int t){if(currentProfile(t)==null)return Result.REFUSED;var old=lease;lease=null;return old==null?Result.UNCHANGED:Result.CHANGED;}
 CorrectedRootBondEligibility.Admission admission(int t){
  var x=lease;if(x==null)return null;try{
   var b=currentProfile(t);if(b==null||!sameCharacter(x.session,x.life,x.role,b.session(),b.life(),b.profile().role())){lease=null;return null;}
   var read=gate.selectionOwned(x.specimen,t);var root=eligible(read,b,t);
   if(read==null||root==null||!root.equals(x.root)||read.party()!=x.party||read.pokemon()!=x.pokemon||!x.affinity.valid()||!x.affinity.equals(deck.derive(actor.method_5667(),x.root.family(),x.specimen,x.pokemon.getPrimaryType(),x.pokemon.getSecondaryType()))||!b.same(currentProfile(t))){lease=null;return null;}
   return new CorrectedRootBondEligibility.Admission(b.profile(),b.session(),b.life(),b.combatProfile(),b.room(),x.bond,x.specimen,x.affinity,x.activation);
  }catch(RuntimeException|LinkageError denied){lease=null;return null;}
 }
 Scope scope(int t){
  var a=admission(t);var x=lease;if(a==null||x==null)return null;
  // Southern source controllers retain historic F72..F90 labels; canonical family ID remains F072..F090 in the cap policy.
  var family=x.root.family();if(Integer.parseInt(family.substring(1))>=72)family="F"+family.substring(2);
  return new Scope(server,world,actor,connection,a.session(),a.life(),a.combatProfile(),a.room(),a.activeBond(),actor.method_5667(),a.specimen(),family,CorrectedRootBondEligibility.role(a.profile().role()),a.affinity());
 }
 record Slot(int index,String label,boolean eligible,boolean active){}
 List<Slot> slots(int t){try{
  var b=currentProfile(t);if(b==null)return null;var party=Cobblemon.INSTANCE.getStorage().getParty(actor);if(party==null||!actor.method_5667().equals(party.getPlayerUUID()))return null;
  var active=admission(t);var out=new ArrayList<Slot>();for(int i=0;i<6;i++){var p=party.get(i);if(p==null){out.add(new Slot(i,"Empty",false,false));continue;}
   var read=gate.selectionOwned(p.getUuid(),t);var root=eligible(read,b,t);boolean eligible=root!=null&&read.party()==party&&read.pokemon()==p&&party.get(i)==p;
   var species=p.getSpecies();String name=species==null?"Unknown Pokémon":species.getName();if(name==null||!name.matches("[A-Za-z0-9 .'-]{1,60}"))name="Unknown Pokémon";
   out.add(new Slot(i,name+(eligible?"":" (not eligible)"),eligible,eligible&&active!=null&&active.specimen().equals(p.getUuid())));
  }return b.same(currentProfile(t))?List.copyOf(out):null;
 }catch(RuntimeException|LinkageError denied){return null;}}
 String label(int t){var a=admission(t);var x=lease;if(a==null||x==null)return "Bond cleared";String species=x.root.species().substring("cobblemon:".length());return "Bond: "+Character.toUpperCase(species.charAt(0))+species.substring(1)+" | "+x.affinity.name()+" affinity | "+x.affinity.cap()+"% cap";}
 static boolean sameCharacter(Object session,Object life,int role,Object nextSession,Object nextLife,int nextRole){return session!=null&&life!=null&&session==nextSession&&life==nextLife&&role>=1&&role<=6&&role==nextRole;}
 /** Only a same-tick Unit rebind can carry this lease. Re-read the native specimen before releasing old gate. */
 boolean detach(int t){try{if(currentProfile(t)==null)return false;if(lease!=null)admission(t);gate=null;return true;}catch(RuntimeException|LinkageError denied){return false;}}
 void retire(){retired=true;lease=null;gate=null;}
}
