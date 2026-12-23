package origins.partybond.root;
import java.util.*;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import origins.huntxp.Stage33ClassProfileView;
import static origins.partybond.root.PrivateCombatInputScheduler.*;
import static origins.partybond.root.RootBondPolicy.*;
/** OFF exact corrected six-role, current actual standard-owned native root and independent active-Bond custody. Not the reserved pilot. */
final class CorrectedRootBondEligibility{
 record Admission(Stage33ClassProfileView profile,Object session,Object life,Object combatProfile,Object room,Object activeBond,UUID specimen,Object affinity,Object activation){
  boolean same(Admission x){return x!=null&&profile!=null&&x.profile!=null&&profile.sameLoadout(x.profile)&&session!=null&&session==x.session&&life!=null&&life==x.life&&combatProfile!=null&&combatProfile==x.combatProfile&&room!=null&&room==x.room&&activeBond!=null&&activeBond==x.activeBond&&specimen!=null&&specimen.equals(x.specimen)&&affinity!=null&&affinity==x.affinity&&activation!=null&&activation==x.activation;}}
 interface Authority{Admission current(MinecraftServer s,class_3218 w,class_3222 p,int t);}
 private final MinecraftServer server;private final class_3218 world;private final class_3222 player;private final NativeRootBondEligibility nativeOwned;private final RootBondPolicy registry;private final Authority authority;
 CorrectedRootBondEligibility(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility ownership,RootBondPolicy registry,Authority authority){server=s;world=w;player=p;nativeOwned=ownership;this.registry=registry;this.authority=authority;}
 static Role role(int n){return switch(n){case 1->Role.WARRIOR;case 2->Role.ROGUE;case 3->Role.HUNTER;case 4->Role.MAGE;case 5->Role.PRIEST;case 6->Role.GUARDIAN;default->null;};}
 static boolean motif(Role r,Entry e){return r!=null&&r!=Role.GUARDIAN_RESERVED&&e!=null&&r.name().equalsIgnoreCase(e.designMotif());}
 private boolean exact(Admission a,int t){return a!=null&&a.same(a)&&a.profile.correctedSelected()&&role(a.profile.role())!=null&&a.profile.account().equals(player.method_5667())&&a.profile.current(server,world,player,a.session,a.life,a.combatProfile,a.room,t)&&player.method_37908()==world&&player.field_13987!=null&&player.field_13987.method_32311()==player;}
 static final class Verified{
  private final Admission admission;private final Read owned;private final Entry entry;
  private Verified(Admission a,Read r,Entry e){admission=a;owned=r;entry=e;}
  boolean sameLoadout(Verified x){return x!=null&&admission.same(x.admission)&&owned.server()==x.owned.server()&&owned.world()==x.owned.world()&&owned.player()==x.owned.player()&&owned.session()==x.owned.session()&&owned.party()==x.owned.party()&&owned.pokemon()==x.owned.pokemon()&&owned.pokemonId().equals(x.owned.pokemonId())&&entry.equals(x.entry);}
  boolean matches(Scope s,int t){return s!=null&&s.valid()&&s.server()==owned.server()&&s.world()==owned.world()&&s.actor()==owned.player()&&s.session()==admission.session&&s.life()==admission.life&&s.profile()==admission.combatProfile&&s.room()==admission.room&&s.bond()==admission.activeBond&&s.account().equals(owned.account())&&s.specimen().equals(owned.pokemonId())&&(entry.family().equals(s.family())||s.family().matches("F[1-9][0-9]")&&entry.family().equals("F0"+s.family().substring(1)))&&s.role()==CorrectedRootBondEligibility.role(admission.profile.role())&&s.affinity()==admission.affinity&&owned.tick()==t;}
  CorrectedBondDeck.Affinity nativeAffinity(){return admission.affinity instanceof CorrectedBondDeck.Affinity a&&a.valid()?a:null;}
  // Read-only original objects retained by a scoped pre-freeze witness.
  Read originalOwned(){return owned;}Admission originalAdmission(){return admission;}
  String family(){return entry.family();}String species(){return entry.species();}Object actor(){return owned.player();}Object world(){return owned.world();}int tick(){return owned.tick();}int level(){return admission.profile().level();}String profileSha(){return admission.profile().nativeProfileSha();}long profileRevision(){return admission.profile().profileRevision();}Role role(){return CorrectedRootBondEligibility.role(admission.profile.role());}UUID specimen(){return owned.pokemonId();}
 }
 Verified exact(int t){if(server==null||world==null||player==null||nativeOwned==null||registry==null||authority==null||!server.method_18854()||server.method_3780()!=t)return null;try{var a=authority.current(server,world,player,t);if(!exact(a,t))return null;var first=nativeOwned.correctedOwned(world,player,t,a.specimen);if(first==null||first.session()!=a.session)return null;var entry=registry.entries().get(first.species());if(!motif(role(a.profile.role()),entry))return null;var b=authority.current(server,world,player,t);var second=nativeOwned.correctedOwned(world,player,t,a.specimen);return exact(b,t)&&a.same(b)&&first.same(second)?new Verified(b,second,entry):null;}catch(RuntimeException|LinkageError e){return null;}}
}
