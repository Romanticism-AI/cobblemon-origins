package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.*;
import com.cobblemon.mod.common.entity.pokemon.PokemonEntity;
import net.minecraft.*;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.*;

/** OFF F072–F076 exact direct native player-versus-world damage. Independent lanes, no auto registration.
 * Partial candidate: exact Edge Leap bonus and Pack Cue direct native observer; remaining variants held.
 * No movement, item issuance, hidden tracking, aggro mutation, or reward writer. */
final class NativeSouthernDirect {
    enum Element{DRAGON,FIRE,NORMAL,DARK,ROCK,GRASS,PHYSICAL,WATER,GROUND,BUG}
    enum Family{
        GIBLE("F072",PlayerClass.ROGUE),GROWLITHE("F073",PlayerClass.HUNTER),HAPPINY("F074",PlayerClass.PRIEST),
        HOUNDOUR("F075",PlayerClass.HUNTER),LARVITAR("F076",PlayerClass.WARRIOR),NACLI("F077",PlayerClass.PRIEST),NUMEL("F078",PlayerClass.MAGE),PETILIL("F079",PlayerClass.PRIEST),PONYTA("F080",PlayerClass.HUNTER),SANDILE("F082",PlayerClass.ROGUE),TORCHIC("F084",PlayerClass.WARRIOR),POLIWAG("F088",PlayerClass.WARRIOR),TRAPINCH("F085",PlayerClass.HUNTER),VULPIX("F086",PlayerClass.MAGE),PARAS("F087",PlayerClass.PRIEST),DIGLETT("F090",PlayerClass.ROGUE);
        final String id;final PlayerClass role;Family(String id,PlayerClass role){this.id=id;this.role=role;}
    }
    enum Skill{
        CHOMP(Family.GIBLE,Element.DRAGON,5,2.9,110),SCENT(Family.GROWLITHE,Element.FIRE,5,15,105),
        CAUTERIZE(Family.GROWLITHE,Element.FIRE,9,15,125),PEBBLE(Family.HAPPINY,Element.NORMAL,4,11,85),
        CALL(Family.HOUNDOUR,Element.DARK,6,13,70),BOLT(Family.HOUNDOUR,Element.DARK,4,14,105),
        GRAVEL(Family.LARVITAR,Element.ROCK,5,3,105),SALT_FLICK(Family.NACLI,Element.ROCK,5,12,95),KILN_SHOT(Family.NUMEL,Element.FIRE,5,14,105),LEAF_DART(Family.PETILIL,Element.GRASS,5,12,115),CINDER_SHOT(Family.PONYTA,Element.FIRE,6,17,120),SANDILE_BITE(Family.SANDILE,Element.DARK,5,2.6,120),ASSURANCE(Family.SANDILE,Element.DARK,8,3,145),PECK(Family.TORCHIC,Element.PHYSICAL,5,2.6,125),POUND(Family.POLIWAG,Element.NORMAL,5,2.8,125),WATER_GUN(Family.POLIWAG,Element.WATER,6,8,115),
        SAND_SPIT(Family.TRAPINCH,Element.GROUND,5,15,118),VULPIX_EMBER(Family.VULPIX,Element.FIRE,5,15,115),
        LEECH_LIFE(Family.PARAS,Element.BUG,6,3,112),POLLEN_PUFF(Family.PARAS,Element.GRASS,7,12,110),
        MUD_SLAP(Family.DIGLETT,Element.GROUND,5,9,102),DIGLETT_SCRATCH(Family.DIGLETT,Element.NORMAL,5,2.4,136);
        final Family family;final Element element;final int cast,pct;final double range;final SouthernDirectCooldownLedger.Lane lane;
        Skill(Family f,Element e,int c,double r,int p){family=f;element=e;cast=c;range=r;pct=p;lane=SouthernDirectCooldownLedger.Lane.valueOf(name());}
    }
    enum Step{AIM,FINISH}
    enum State{OFF,REFUSED,WINDUP,HIT,CONSUMED,UNKNOWN}
    enum Kind{NORMAL,ELITE,BOSS,IMMUNE,EXCLUDED,UNKNOWN}
    enum Control{NONE,APPLIED,KEPT,TERMINAL}
    record Result(State state,int pct,boolean marked,Control control){}
    record Scope(Object session,Object life,Object profile,Object bond,Object fight,UUID root,Family family,NativeLitwickWicklight.Room room,boolean affinityExact){
        boolean valid(){return session!=null&&life!=null&&profile!=null&&bond!=null&&fight!=null&&root!=null&&!root.equals(new UUID(0,0))&&family!=null&&room!=null&&room.generation()!=null&&room.collider()!=null&&affinityExact;}
        boolean same(Scope s){return s!=null&&valid()&&s.valid()&&session==s.session&&life==s.life&&profile==s.profile&&bond==s.bond&&fight==s.fight&&root.equals(s.root)&&family==s.family&&room.equals(s.room)&&room.generation()==s.room.generation()&&room.collider()==s.room.collider();}
    }
    record Action(UUID id,Object cue,Skill skill,PokemonEntity target,int milliB,Object classifier,boolean exclusive){
        boolean valid(){return id!=null&&!id.equals(new UUID(0,0))&&cue!=null&&skill!=null&&target!=null&&milliB>0&&milliB<=1_000_000&&classifier!=null&&classifier!=cue&&classifier!=target&&exclusive;}
        boolean same(Action a){return a!=null&&valid()&&a.valid()&&id.equals(a.id)&&cue==a.cue&&skill==a.skill&&target==a.target&&milliB==a.milliB&&classifier==a.classifier;}
    }
    record Contact(PokemonEntity e,UUID entity,UUID pokemon,Kind kind,V at){}
    record Permit(UUID id,Object operation,Action action,Contact contact,class_1282 source,float amount,int tick,boolean exclusive){}
    record Receipt(Object observer,Permit permit,class_1282 source,PokemonEntity target,int tick,float amount,int pct,int multiplierBps,int groundPct,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,Element element,boolean noProc){}
    record Pending(Object cue,Scope scope,Action action,Object connection,PartyStatus party,int due){}
    record Mark(Contact target,Skill origin,int expires){}
    record HealPower(Object evaluator,int milliH){boolean valid(){return evaluator!=null&&milliH>0&&milliH<=1_000_000;}boolean same(HealPower b){return b!=null&&valid()&&b.valid()&&evaluator==b.evaluator&&milliH==b.milliH;}}
    record LeechReceipt(Object observer,Object operation,Action action,int tick,class_3222 actor,float before,float after,float max,float grant,boolean noProc){}
    record Recovery(Object evaluator,int base){boolean valid(){return evaluator!=null&&base>=4&&base<=100;}boolean same(Recovery r){return r!=null&&valid()&&r.valid()&&evaluator==r.evaluator&&base==r.base;}}
    record PartyStatus(Object revision,Object party,boolean solo,boolean known){
        boolean valid(){return revision!=null&&known&&(solo?party==null:party!=null);}
        boolean same(PartyStatus b){return b!=null&&valid()&&b.valid()&&revision==b.revision&&party==b.party&&solo==b.solo;}
    }
    interface Authority{
        Scope current(MinecraftServer s,class_3218 w,class_3222 p,int t);
        Action action(Scope s,Object cue,Skill k,Step step,int t);
        boolean accepted(Scope s,Action a,Object cue,Step step,int t);
        Kind classify(Scope s,PokemonEntity e,int t);
        boolean exclusiveBank(class_3218 w,NativeF023SlowLeaseBank bank,int t);
        /** Full exact relevant native event stream, and NO alternate skills/gear or unimplemented proc that would change this cast.
         * In particular Chomp cannot bypass a valid Edge Leap bonus; Pack Cue must have complete exact direct event custody.
         * Reduced Watchfire Scent must use the exact shared one-use movement proof; Sweep renewal must use the exact shared mark authority. */
        boolean completeBasePolicy(Scope s,Skill k,int t);
        PartyStatus party(Scope s,int t);
        HealPower healingPower(Scope s,int t);
        Object reserveLeech(Scope s,Action a,Permit p,float grant,int t);
        boolean stillLeechReserved(Object operation,int t);
        LeechReceipt settledLeech(Scope s,Object op,Action a,float before,float after,float max,float grant,int t);
        NativeTrapinchPit trapinch(Scope s,int t);
        NativeVulpixFire vulpix(Scope s,int t);
        NativeDiglettBurrow diglett(Scope s,int t);
        NativeGibleEdgeLeap gible(Scope s,int t);
        boolean mixedGround(Scope s,Action a,int groundPct,int t);
        NativeTorchicHeat torchic(Scope s,int t);
        NativePoliwagEddy poliwag(Scope s,int t);
        NativeSandileMoxie sandile(Scope s,int t);
        NativePonytaStride stride(Scope s,int t);
        Recovery recovery(Scope s,Action a,int t);
        Object reserveRecovery(Scope s,Action a,int ticks,int t);
        boolean retainedRecovery(Scope s,Action a,Object token,int ticks,int t);
        PetililNativeGrainBank grains(Scope s,int t); // exact shared, complete admitted effective-combat observer
        /** Independent actor session, exact party membership, consent, and manual-direct/no-proc event authority. */
        boolean eligiblePackHit(Scope s,PartyStatus p,NativePackCueObservation.Receipt hit,int t);
        Permit reserve(Scope s,Action a,Contact c,class_1282 source,float amount,int t);
        boolean stillReserved(Permit p,int t);
        Receipt settled(Scope s,Permit p,int pct,int multiplierBps,int groundPct,boolean accepted,NativeWildDamageEvidence.Evidence field,Control control,int t);
    }
    private final MinecraftServer server;private final class_3218 world;private final class_3222 actor;private final NativeRootBondEligibility eligibility;private final Authority authority;
    private final SouthernDirectCooldownLedger ledger;private final NativeF023SlowLeaseBank bank;
    private Pending pending;private Scope watchfireScope;private int watchfireUntil=-1;private Scope markScope;private Mark mark;private PetililNativeGrainBank grainBank;private NativePonytaStride strideBank;private NativeSandileMoxie sandileBank;private NativeTorchicHeat torchicBank;private NativePoliwagEddy poliwagBank;private NativeTrapinchPit trapBank;private NativeVulpixFire vulpixBank;private NativeDiglettBurrow diglettBank;private NativeGibleEdgeLeap gibleBank;private PartyStatus packParty;private NativeWildDamageEvidence.FieldKey callField;private final HoundourPackCueWindow pack=new HoundourPackCueWindow();
    private final Set<Object> packEvents=Collections.newSetFromMap(new IdentityHashMap<>()),packActions=Collections.newSetFromMap(new IdentityHashMap<>());private final HashSet<NativeWildDamageEvidence.FieldKey> packFields=new HashSet<>();private Object connection,markConnection;private int lastObserved=-1;private boolean busy,retired;
    private final IdentityHashMap<Object,Boolean> ops=new IdentityHashMap<>(),writeOps=new IdentityHashMap<>();private final HashSet<UUID> permits=new HashSet<>(),castIds=new HashSet<>();
    private NativeSouthernDirect(MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility e,Authority a,SouthernDirectCooldownLedger l,NativeF023SlowLeaseBank b){server=s;world=w;actor=p;eligibility=e;authority=a;ledger=l;bank=b;}
    static NativeSouthernDirect candidateOnly(boolean on,MinecraftServer s,class_3218 w,class_3222 p,NativeRootBondEligibility.PrivateAdmission admitted,Authority a,SouthernDirectCooldownLedger l,UUID worldId,NativeF023SlowLeaseBank bank,Path roots,Path catalog)throws IOException{
        if(!on)return new NativeSouthernDirect(null,null,null,null,null,null,null);
        if(s==null||w==null||p==null||admitted==null||a==null||l==null||!l.boundWorld(worldId)||bank==null||roots==null||catalog==null||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w
            ||!a.exclusiveBank(w,bank,s.method_3780())||!"4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2".equals(RootBondPolicy.digest(catalog)))throw new IOException("missing southern native combat custody");
        return new NativeSouthernDirect(s,w,p,NativeRootBondEligibility.candidateOnly(true,s,roots,admitted),a,l,bank);}
    private boolean live(int t){return !retired&&server!=null&&server.method_18854()&&server.method_3780()==t&&actor.method_37908()==world&&actor.method_5805()&&!actor.method_31481()
        &&actor.field_13987!=null&&actor.field_13987.method_32311()==actor&&actor.field_13974.method_14257()==class_1934.field_9216&&server.method_3760().method_14602(actor.method_5667())==actor;}
    private boolean scope(Scope s,int t){return live(t)&&(!busy||actor.field_13987==connection)&&s!=null&&s.valid()&&s.same(authority.current(server,world,actor,t))&&authority.exclusiveBank(world,bank,t);}
    private boolean owned(Scope s,int t){var e=eligibility.observe(world,actor,t,s.root);return e.role()==s.family.role&&e.decision().reason()==Reason.BASE_ELIGIBLE&&s.family.id.equals(e.decision().family())&&e.ownership()!=null&&e.ownership().session()==s.session;}
    private void clearMark(){mark=null;pack.clear();packParty=null;callField=null;}
    private void clear(){watchfireScope=null;watchfireUntil=-1;clearMark();markScope=null;markConnection=null;pending=null;if(grainBank!=null){grainBank.clear();grainBank=null;}strideBank=null;sandileBank=null;torchicBank=null;poliwagBank=null;trapBank=null;vulpixBank=null;diglettBank=null;gibleBank=null;}
    private void sync(Scope s,int t){
        if(markScope==null||!markScope.same(s)||markConnection!=actor.field_13987||lastObserved>=0&&(t<lastObserved||t>lastObserved+1)){clear();markScope=s;markConnection=actor.field_13987;}
        lastObserved=t;
        if(mark!=null&&(t>=mark.expires||!wild(mark.target.e)||!mark.target.entity.equals(mark.target.e.method_5667())||!mark.target.pokemon.equals(mark.target.e.getPokemon().getUuid())
            ||!s.room.contains(v(mark.target.e.method_19538()))||authority.classify(s,mark.target.e,t)!=mark.target.kind))clearMark();
        if(mark!=null&&mark.origin==Skill.CALL&&(packParty==null||!packParty.same(authority.party(s,t))))clearMark();
    }
    boolean advance(int t){if(server==null||!server.method_18854()||busy)return false;if(!live(t)){clear();return false;}
        busy=true;connection=actor.field_13987;try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t)){clear();return false;}sync(s,t);if(s.family==Family.PETILIL){var g=authority.grains(s,t);if(g==null||grainBank!=null&&grainBank!=g||!g.bind(s,actor,world,ledger,t)){clear();return false;}grainBank=g;}if(s.family==Family.PONYTA){var run=authority.stride(s,t);if(run==null||!run.boundLedger(ledger)||strideBank!=null&&strideBank!=run||run.snapshot(server,world,actor,s,t)==null){clear();return false;}strideBank=run;}if(s.family==Family.SANDILE){var m=authority.sandile(s,t);if(m==null||!m.boundLedger(ledger)||sandileBank!=null&&sandileBank!=m||!m.advance(t)){clear();return false;}sandileBank=m;}if(s.family==Family.TORCHIC){var h=authority.torchic(s,t);if(h==null||!h.boundLedger(ledger)||torchicBank!=null&&torchicBank!=h||h.snapshot(server,world,actor,s,t)==null){clear();return false;}torchicBank=h;}if(s.family==Family.POLIWAG){var e=authority.poliwag(s,t);if(e==null||!e.boundLedger(ledger)||poliwagBank!=null&&poliwagBank!=e||e.snapshot(server,world,actor,s,t)==null){clear();return false;}poliwagBank=e;}if(s.family==Family.TRAPINCH){var p=authority.trapinch(s,t);if(p==null||!p.boundLedger(ledger)||trapBank!=null&&trapBank!=p||!p.advance(t)){clear();return false;}trapBank=p;}if(s.family==Family.VULPIX){var f=authority.vulpix(s,t);if(f==null||!f.boundLedger(ledger)||vulpixBank!=null&&vulpixBank!=f||f.snapshot(server,world,actor,s,t)==null){clear();return false;}vulpixBank=f;}if(s.family==Family.DIGLETT){var d=authority.diglett(s,t);if(d==null||!d.boundLedger(ledger)||diglettBank!=null&&diglettBank!=d||d.snapshot(server,world,actor,s,t)==null){clear();return false;}diglettBank=d;}if(s.family==Family.GIBLE){var g=authority.gible(s,t);if(g==null||!g.boundLedger(ledger)||gibleBank!=null&&gibleBank!=g||!g.advance(t)){clear();return false;}gibleBank=g;}return true;}
        catch(RuntimeException|LinkageError ex){clear();return false;}finally{busy=false;connection=null;}}
    private static V v(class_243 p){return new V(p.field_1352,p.field_1351,p.field_1350);}
    private static Body body(PokemonEntity e){var b=e.method_5829();return new Body(new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324));}
    private boolean wild(PokemonEntity e){if(e==null||e.method_37908()!=world||!e.method_5805()||e.method_31481()||world.method_14190(e.method_5667())!=e||e.getBattleId()!=null||e.isBattling()||e.isBattleClone())return false;
        var p=e.getPokemon();return p!=null&&p.getUuid()!=null&&!p.getUuid().equals(new UUID(0,0))&&p.getEntity()==e&&!p.isBattleClone()&&!p.isPlayerOwned()&&!p.isNPCOwned()&&p.getOwnerUUID()==null&&p.getOriginalTrainer()==null&&p.getStoreCoordinates().get()==null&&p.getCurrentHealth()>0;}
    private static class_238 box(V a,V b,double w){return new class_238(Math.min(a.x(),b.x())-w,Math.min(a.y(),b.y())-w,Math.min(a.z(),b.z())-w,Math.max(a.x(),b.x())+w,Math.max(a.y(),b.y())+w,Math.max(a.z(),b.z())+w);}
    private boolean loaded(Scope s,class_238 b){if(!s.room.contains(new V(b.field_1323,b.field_1322,b.field_1321))||!s.room.contains(new V(b.field_1320,b.field_1325,b.field_1324)))return false;
        var border=world.method_8621();for(double x:new double[]{b.field_1323,b.field_1320})for(double z:new double[]{b.field_1321,b.field_1324})if(!border.method_35317(x,z))return false;
        for(int x=(int)Math.floor(b.field_1323)>>4;x<=((int)Math.floor(b.field_1320)>>4);x++)for(int z=(int)Math.floor(b.field_1321)>>4;z<=((int)Math.floor(b.field_1324)>>4);z++)
            if(world.method_14178().method_21730(x,z)==null)return false;return true;}
    private boolean ray(Scope s,V a,V b){return loaded(s,box(a,b,0))&&world.method_17742(new class_3959(new class_243(a.x(),a.y(),a.z()),new class_243(b.x(),b.y(),b.z()),class_3959.class_3960.field_17558,class_3959.class_242.field_1348,actor))
        .method_17783()==class_239.class_240.field_1333;}
    private Contact direct(Scope s,PokemonEntity e,int t,double range){
        if(!wild(e))return null;var k=authority.classify(s,e,t);if(k==null||k==Kind.UNKNOWN||k==Kind.EXCLUDED)return null;
        var eye=v(actor.method_33571());var d=v(actor.method_5828(1));var b=body(e);var p=NativeVanilliteIceBeam.contact(eye,d,b.min(),b.max(),range);if(p==null||eye.distance2(p)<=1e-12||!ray(s,eye,p))return null;
        double n=Math.sqrt(eye.distance2(p));for(var other:world.method_8333(actor,box(eye,p,.001),x->x instanceof class_1309&&x!=e&&x.method_5805())){
            var q=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,d,new V(q.field_1323,q.field_1322,q.field_1321),new V(q.field_1320,q.field_1325,q.field_1324),n))return null;}
        return new Contact(e,e.method_5667(),e.getPokemon().getUuid(),k,p);}
    static int rangeBonus(Skill k,V eye,V hit){return k==Skill.CINDER_SHOT&&eye!=null&&hit!=null&&eye.valid()&&hit.valid()&&eye.distance2(hit)>81?10:0;}
    static int slow(Kind k,boolean scented){return !scented?0:k==Kind.NORMAL?30:k==Kind.ELITE?15:0;}
    static int duration(Kind k,boolean scented){return !scented?0:k==Kind.NORMAL?40:k==Kind.ELITE?20:0;}
    static int slow(Skill skill,Kind k,boolean scented){return skill==Skill.MUD_SLAP?k==Kind.NORMAL?12:k==Kind.ELITE?5:0:slow(k,scented);}
    static int duration(Skill skill,Kind k,boolean scented){return skill==Skill.MUD_SLAP?k==Kind.NORMAL?20:k==Kind.ELITE?15:0:duration(k,scented);}
    private static NativeF023SlowLeaseBank.Source slowSource(Skill k){return k==Skill.MUD_SLAP?NativeF023SlowLeaseBank.Source.F090_MUD_SLAP:NativeF023SlowLeaseBank.Source.F073_CAUTERIZING_SHOT;}
    static boolean exactMark(Mark mark,Contact c,int t,Skill origin){
        return mark!=null&&c!=null&&t>=0&&t<mark.expires&&mark.origin==origin&&c.e==mark.target.e&&c.entity.equals(mark.target.entity)&&c.pokemon.equals(mark.target.pokemon)&&c.kind==mark.target.kind;}
    /** Consumes one opaque real native pre/post direct hit after a Call Quarry mark. No effect on damage or aggro. */
    boolean observePack(NativePackCueObservation.Receipt hit,int t){
        if(hit==null||!live(t)||busy||!advance(t))return false;busy=true;connection=actor.field_13987;
        try{
            var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t)||s.family!=Family.HOUNDOUR||mark==null||mark.origin!=Skill.CALL||packParty==null||hit.tick()!=t||hit.target()!=mark.target.e||hit.field()==null||
                !hit.current(server,world,t)||!hit.field().confirmedTarget(world,hit.target(),t)||!NativePackCueObservation.directSource(hit.source(),hit.actor())||callField==null||callField.equals(hit.field().fieldKey())||!packParty.same(authority.party(s,t))||!authority.eligiblePackHit(s,packParty,hit,t))return false;
            if(packEvents.size()>=65536||packActions.size()>=65536||packFields.size()>=65536){revoke();return false;}
            if(packEvents.contains(hit.event())||packActions.contains(hit.action())||packFields.contains(hit.field().fieldKey()))return false;
            packEvents.add(hit.event());packActions.add(hit.action());packFields.add(hit.field().fieldKey());
            if(hit.actor()==actor){if(packParty.solo)pack.ownIntervening(t);return false;}
            if(packParty.solo||!pack.canAlly(t))return false;
            var now=world.method_8510();var owner=actor.method_5667();if(!ledger.ready(owner,SouthernDirectCooldownLedger.Lane.PACK_CUE,now))return false;
            var cd=ledger.reserve(owner,s.root,SouthernDirectCooldownLedger.Lane.PACK_CUE,now);
            if(cd==null||!ledger.retains(cd,now)||!packParty.same(authority.party(s,t))||!scope(s,t)||!authority.eligiblePackHit(s,packParty,hit,t)||!pack.earnAlly(t)){revoke();return false;}
            return true;
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return false;}finally{busy=false;connection=null;}
    }
    /** Unique private mark snapshot: even absence is evidence only under exact same live native root. */
    static final class ScentSnapshot{
        private final Scope scope;private final Mark mark;
        private ScentSnapshot(Scope scope,Mark mark){this.scope=scope;this.mark=mark;}
        boolean same(ScentSnapshot x){return x!=null&&scope.same(x.scope)&&mark==x.mark;}
        boolean matches(PokemonEntity e,UUID entity,UUID pokemon,int tick){return mark!=null&&mark.origin==Skill.SCENT&&mark.target.e==e&&mark.target.entity.equals(entity)&&mark.target.pokemon.equals(pokemon)&&tick<mark.expires;}
    }
    ScentSnapshot scentSnapshot(MinecraftServer server,class_3218 world,class_3222 owner,Scope expected,int t){
        if(this.server!=server||this.world!=world||this.actor!=owner||expected==null||expected.family!=Family.GROWLITHE||!advance(t)||!expected.same(markScope))return null;
        return new ScentSnapshot(markScope,mark);}
    boolean stillScent(ScentSnapshot x,Scope expected,int t){
        return x!=null&&advance(t)&&expected!=null&&expected.same(markScope)&&x.scope.same(markScope)&&x.mark==mark;}
    enum WatchfireResult{ARMED,NO_VISIBLE_SCENT,REFUSED}
    WatchfireResult armWatchfire(Scope s,ScentSnapshot snapshot,NativeSouthernPaceStep.WatchfireMotion motion,int t){
        if(motion==null||!motion.current(server,world,actor,s,t)||!stillScent(snapshot,s,t))return WatchfireResult.REFUSED;
        var marked=snapshot.mark;if(marked==null||marked.origin!=Skill.SCENT||!wild(marked.target.e)||t>=marked.expires)return WatchfireResult.NO_VISIBLE_SCENT;
        var e=marked.target.e;var kind=authority.classify(s,e,t);if(kind==null||kind==Kind.UNKNOWN)return WatchfireResult.REFUSED;if(kind==Kind.EXCLUDED)return WatchfireResult.NO_VISIBLE_SCENT;
        var eye=v(actor.method_33571());var target=NativeBeldumPolarity.nearest(eye,body(e));if(target==null||eye.distance2(target)<=1e-12||eye.distance2(target)>225||!ray(s,eye,target))return WatchfireResult.NO_VISIBLE_SCENT;
        double distance=Math.sqrt(eye.distance2(target));var direction=new V((target.x()-eye.x())/distance,(target.y()-eye.y())/distance,(target.z()-eye.z())/distance);
        for(var other:world.method_8333(actor,box(eye,target,.001),q->q instanceof class_1309&&q!=e&&q.method_5805())){var b=other.method_5829();if(NativeHoothootDreamEater.intersects(eye,direction,new V(b.field_1323,b.field_1322,b.field_1321),new V(b.field_1320,b.field_1325,b.field_1324),distance))return WatchfireResult.NO_VISIBLE_SCENT;}
        if(!stillScent(snapshot,s,t)||!motion.current(server,world,actor,s,t)||!wild(e)||!eye.equals(v(actor.method_33571()))||!target.equals(NativeBeldumPolarity.nearest(eye,body(e))))return WatchfireResult.REFUSED;
        watchfireScope=s;watchfireUntil=t+60;return WatchfireResult.ARMED;}
    private int scentWindup(Scope s,int t){return watchfireScope!=null&&watchfireScope.same(s)&&t<watchfireUntil?3:5;}
    int previewScent(int t){if(!advance(t)||markScope==null||markScope.family!=Family.GROWLITHE)return -1;return scentWindup(markScope,t);}
    boolean refreshScent(ScentSnapshot x,Scope expected,NativeGrowlitheArea.Refresh proof,int t){
        if(proof==null||proof.tick()!=t||proof.field()==null||!proof.field().confirmedTarget(world,proof.target(),t)||!stillScent(x,expected,t)||x.mark==null||!x.matches(proof.target(),proof.target().method_5667(),proof.target().getPokemon().getUuid(),t)||!wild(proof.target()))return false;
        mark=new Mark(x.mark.target,Skill.SCENT,t+140);return true;
    }
    PetililNativeGrainBank sharedGrains(MinecraftServer server,class_3218 world,class_3222 actor,Scope s,int t){
        return this.server==server&&this.world==world&&this.actor==actor&&s!=null&&s.family==Family.PETILIL&&advance(t)&&s.same(markScope)?grainBank:null;}
    NativeTorchicHeat sharedTorchic(MinecraftServer server,class_3218 world,class_3222 actor,Scope s,int t){return this.server==server&&this.world==world&&this.actor==actor&&s!=null&&s.family==Family.TORCHIC&&advance(t)&&s.same(markScope)?torchicBank:null;}
    NativePoliwagEddy sharedPoliwag(MinecraftServer server,class_3218 world,class_3222 actor,Scope s,int t){return this.server==server&&this.world==world&&this.actor==actor&&s!=null&&s.family==Family.POLIWAG&&advance(t)&&s.same(markScope)?poliwagBank:null;}
    private boolean leech(Scope s,Action a,Permit p,int t){
        if(!scope(s,t)||!owned(s,t))return false;float before=actor.method_6032(),max=actor.method_6063();
        if(!Float.isFinite(before)||!Float.isFinite(max)||before<=0||before>max)return false;if(before==max)return true;
        var h=authority.healingPower(s,t);if(h==null||!h.valid()||h.evaluator==a.classifier)return false;
        int hp=NativeHoothootDreamEater.milliCeil(before),cap=NativeHoothootDreamEater.milliFloor(max);int raw=(int)Math.min((long)h.milliH*25/100,Math.max(0,cap-hp));
        float grant=NativeSeelDivingRescue.healFloat(raw,before,max);if(grant<=0)return true;
        var op=authority.reserveLeech(s,a,p,grant,t);if(op==null||op==p.operation||op==a.cue||op==h.evaluator||writeOps.size()>=65536||writeOps.put(op,Boolean.TRUE)!=null||!authority.stillLeechReserved(op,t)||!scope(s,t)||!owned(s,t)||!h.same(authority.healingPower(s,t))||before!=actor.method_6032()||max!=actor.method_6063())return false;
        actor.method_6025(grant);float after=actor.method_6032();var r=authority.settledLeech(s,op,a,before,after,max,grant,t);
        return r!=null&&r.observer!=null&&r.observer!=op&&r.observer!=h.evaluator&&r.operation==op&&r.action==a&&r.actor==actor&&r.tick==t&&r.before==before&&r.after==after&&r.max==max&&r.grant==grant&&r.noProc
            &&NativeSeelDivingRescue.exactHeal(before,after,max,grant)&&after==actor.method_6032()&&max==actor.method_6063()&&scope(s,t)&&authority.stillLeechReserved(op,t);}
    boolean boundLedger(MinecraftServer s,class_3218 w,class_3222 p,SouthernDirectCooldownLedger l){return server==s&&world==w&&actor==p&&ledger==l&&!retired;}
    private static Result no(State s){return new Result(s,0,false,Control.NONE);}
    Result cast(Object cue,int t,Step step,Skill k){
        if(!live(t)||busy||cue==null||step==null||k==null||t>Integer.MAX_VALUE-200)return no(State.OFF);
        if(!advance(t))return no(State.REFUSED);if(pending!=null&&t>pending.due)pending=null;
        if(step==Step.AIM&&pending!=null||step==Step.FINISH&&(pending==null||pending.cue!=cue||pending.due!=t||pending.action.skill!=k))return no(State.REFUSED);
        busy=true;connection=actor.field_13987;
        try{var s=authority.current(server,world,actor,t);if(!scope(s,t)||!owned(s,t)||s.family!=k.family||!authority.completeBasePolicy(s,k,t))return no(State.REFUSED);sync(s,t);
            if(k==Skill.LEAF_DART&&(grainBank==null||authority.grains(s,t)!=grainBank)||k==Skill.CINDER_SHOT&&(strideBank==null||authority.stride(s,t)!=strideBank)||k.family==Family.SANDILE&&(sandileBank==null||authority.sandile(s,t)!=sandileBank)||k.family==Family.TORCHIC&&(torchicBank==null||authority.torchic(s,t)!=torchicBank)||k.family==Family.POLIWAG&&(poliwagBank==null||authority.poliwag(s,t)!=poliwagBank)||k.family==Family.TRAPINCH&&(trapBank==null||authority.trapinch(s,t)!=trapBank)||k.family==Family.VULPIX&&(vulpixBank==null||authority.vulpix(s,t)!=vulpixBank)||k.family==Family.DIGLETT&&(diglettBank==null||authority.diglett(s,t)!=diglettBank)||k.family==Family.GIBLE&&(gibleBank==null||authority.gible(s,t)!=gibleBank))return no(State.REFUSED);
            var a=authority.action(s,cue,k,step,t);
            if(a==null||!a.valid()||a.cue!=cue||a.skill!=k||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t))return no(State.REFUSED);
            var c=direct(s,a.target,t,k.range);if(c==null||!c.equals(direct(s,a.target,t,k.range)))return no(State.REFUSED);
            long now=world.method_8510();var owner=actor.method_5667();
            PartyStatus party=k.family==Family.HOUNDOUR?authority.party(s,t):null;
            if(k.family==Family.HOUNDOUR&&(party==null||!party.valid()||!party.same(authority.party(s,t))))return no(State.REFUSED);
            if(step==Step.AIM){if(!ledger.ready(owner,k.lane,now)||ops.containsKey(cue)||castIds.contains(a.id))return no(State.REFUSED);int cast=k==Skill.SCENT?scentWindup(s,t):k.cast;if(k==Skill.SCENT&&(!(cue instanceof PrivateCombatInputScheduler.Cue typed)||typed.due()-typed.start()!=cast||typed.request().skill()!=PrivateCombatInputScheduler.Skill.SOUTH_SCENT_SHOT))return no(State.REFUSED);if(k==Skill.SCENT&&cast==3){watchfireScope=null;watchfireUntil=-1;}if(k==Skill.PECK&&!torchicBank.startPeck(s,cue,a.id,t))return no(State.REFUSED);pending=new Pending(cue,s,a,connection,party,t+cast);return no(State.WINDUP);}
            var old=pending;pending=null;
            if(old==null||old.connection!=connection||!old.scope.same(s)||!old.action.same(a)||(party==null?old.party!=null:!party.same(old.party))||ops.size()>=65536||ops.containsKey(cue)||castIds.size()>=65536||castIds.contains(a.id)||!ledger.ready(owner,k.lane,now))return no(State.REFUSED);
            boolean scented=k==Skill.CAUTERIZE&&exactMark(mark,c,t,Skill.SCENT);
            var src=actor.method_48923().method_48802(actor);
            if(src.method_5526()!=actor||src.method_5529()!=actor||!src.method_49708(class_8111.field_42320)||src.method_48789(class_8103.field_42969)||src.method_48789(class_8103.field_42241)||src.method_48789(class_8103.field_42242)||src.method_48789(class_8103.field_42243)||src.method_48789(class_8103.field_42244)||src.method_48789(class_8103.field_42245)||src.method_48789(class_8103.field_43116))return no(State.REFUSED);
            boolean called=k==Skill.BOLT&&exactMark(mark,c,t,Skill.CALL)&&packParty!=null&&packParty.same(party);
            int bonus=called?pack.bonus(t,party.solo,ledger.ready(owner,SouthernDirectCooldownLedger.Lane.PACK_CUE,now)):0;
            var castEye=v(actor.method_33571());
            NativePonytaStride.Snapshot stride=k==Skill.CINDER_SHOT?strideBank.snapshot(server,world,actor,s,t):null;
            Recovery recovery=k==Skill.CINDER_SHOT?authority.recovery(s,a,t):null;
            if(k==Skill.CINDER_SHOT&&(stride==null||recovery==null||!recovery.valid()||recovery.evaluator==cue))return no(State.REFUSED);
            int recover=k==Skill.CINDER_SHOT?NativePonytaStride.recovery(recovery.base,stride.active(t)):0;
            NativeSandileMoxie.Move duneMove=k==Skill.SANDILE_BITE?NativeSandileMoxie.Move.BITE:k==Skill.ASSURANCE?NativeSandileMoxie.Move.ASSURANCE:null;
            var dune=duneMove==null?null:sandileBank.prepare(server,world,actor,s,c.e,duneMove,t);
            if(duneMove!=null&&dune==null)return no(State.REFUSED);
            var sand=k==Skill.SAND_SPIT?trapBank.sandPlan(server,world,actor,s,c.e,castEye.distance2(c.at),t):null;
            if(k==Skill.SAND_SPIT&&sand==null)return no(State.REFUSED);
            var leap=k==Skill.CHOMP?gibleBank.chomp(server,world,actor,s,c.e,t):null;if(k==Skill.CHOMP&&leap==null)return no(State.REFUSED);
            int pct=dune==null?k.pct+bonus+rangeBonus(k,castEye,c.at)+(sand==null?0:sand.bonus())+(leap!=null&&leap.bonus()?15:0):dune.pct();
            var flash=k==Skill.VULPIX_EMBER?vulpixBank.snapshot(server,world,actor,s,t):null;
            if(k==Skill.VULPIX_EMBER&&flash==null)return no(State.REFUSED);
            int factor=flash==null?10000:flash.multiplier(t);
            var dig=k.family==Family.DIGLETT?diglettBank.snapshot(server,world,actor,s,t):null;
            if(k.family==Family.DIGLETT&&dig==null)return no(State.REFUSED);
            int groundPct=dig!=null&&dig.active()&&castEye.distance2(c.at)<=9?32:0;
            if(groundPct>0&&!authority.mixedGround(s,a,groundPct,t))return no(State.REFUSED);
            double exact=(double)a.milliB*(pct+groundPct)*factor/1000000000L;float amount=(float)exact;if(amount>exact)amount=Math.nextDown(amount);
            NativeF023SlowLeaseBank.Target slowTarget=null;
            if(slow(k,c.kind,scented)>0){var attr=c.e.method_5996(class_5134.field_23719);if(attr==null)return no(State.REFUSED);
                slowTarget=new NativeF023SlowLeaseBank.Target(world,c.e,c.entity,s.room.generation(),attr,true);
                if(!bank.canOffer(slowSource(k),slowTarget,slow(k,c.kind,scented),duration(k,c.kind,scented),t))return no(State.REFUSED);}
            var p=authority.reserve(s,a,c,src,amount,t);
            if(p==null||p.id==null||p.id.equals(new UUID(0,0))||p.operation==null||p.operation==cue||p.action!=a||p.contact!=c||p.source!=src||p.amount!=amount||p.tick!=t||!p.exclusive||permits.size()>=65536||permits.contains(p.id)||writeOps.containsKey(p.operation)||!authority.stillReserved(p,t))return no(State.REFUSED);
            permits.add(p.id);writeOps.put(p.operation,Boolean.TRUE);ops.put(cue,Boolean.TRUE);castIds.add(a.id);
            var cd=ledger.reserve(owner,s.root,k.lane,now);
            if(cd==null||!ledger.retains(cd,now)){revoke();return no(State.UNKNOWN);}
            Object recoveryToken=k==Skill.CINDER_SHOT?authority.reserveRecovery(s,a,recover,t):null;
            if(k==Skill.CINDER_SHOT&&(recoveryToken==null||recoveryToken==cue||recoveryToken==recovery.evaluator||recoveryToken==p.operation||!authority.retainedRecovery(s,a,recoveryToken,recover,t)||!strideBank.still(stride,s,t)||!recovery.same(authority.recovery(s,a,t)))){revoke();return no(State.UNKNOWN);}
            if(cd==null||!ledger.retains(cd,now)||world.method_8510()!=now||!scope(s,t)||!owned(s,t)||!authority.completeBasePolicy(s,k,t)||!a.same(authority.action(s,cue,k,step,t))||!authority.accepted(s,a,cue,step,t)||!c.equals(direct(s,a.target,t,k.range))||!castEye.equals(v(actor.method_33571()))||dune!=null&&!sandileBank.still(dune,s,c.e,duneMove,t)||sand!=null&&!trapBank.still(sand,s,c.e,castEye.distance2(c.at),t)||leap!=null&&!gibleBank.still(leap,s,c.e,t)||flash!=null&&!vulpixBank.still(flash,s,t)||dig!=null&&!diglettBank.still(dig,s,t)||groundPct>0&&!authority.mixedGround(s,a,groundPct,t)||!authority.stillReserved(p,t)||party!=null&&!party.same(authority.party(s,t))){revoke();return no(State.UNKNOWN);}
            var before=NativeWildDamageEvidence.observe(world,c.e,t,true);if(before==null){revoke();return no(State.UNKNOWN);}
            boolean did=c.e.method_5643(src,amount);var after=NativeWildDamageEvidence.observe(world,c.e,t,false);var field=NativeWildDamageEvidence.settle(before,after);
            if(field==null){revoke();return no(State.UNKNOWN);}
            boolean miss=!did&&before.worldHealth()==after.worldHealth()&&before.worldAbsorption()==after.worldAbsorption();
            if(!miss&&!NativeRattataSuckerPunch.confirmed(did,before.worldHealth(),before.worldAbsorption(),after.worldHealth(),after.worldAbsorption(),amount)){revoke();return no(State.UNKNOWN);}
            Control control=Control.NONE;
            if(!miss&&slowTarget!=null){
                if(after.worldHealth()==0)control=Control.TERMINAL;
                else{if(!wild(c.e)||authority.classify(s,c.e,t)!=c.kind||c.e.method_5996(class_5134.field_23719)!=slowTarget.attribute()){revoke();return no(State.UNKNOWN);}
                    var r=bank.apply(slowSource(k),slowTarget,slow(k,c.kind,scented),duration(k,c.kind,scented),t);
                    if(r==NativeF023SlowLeaseBank.Result.APPLIED)control=Control.APPLIED;else if(r==NativeF023SlowLeaseBank.Result.KEPT)control=Control.KEPT;else{revoke();return no(State.UNKNOWN);}}}
            var r=authority.settled(s,p,pct,factor,groundPct,did,field,control,t);
            if(r==null||r.observer==null||r.observer==p.operation||r.observer==a.classifier||r.permit!=p||r.source!=src||r.target!=c.e||r.tick!=t||r.amount!=amount||r.pct!=pct||r.multiplierBps!=factor||r.groundPct!=groundPct||r.accepted!=did||r.field!=field||r.control!=control||r.element!=k.element||!r.noProc||!scope(s,t)||!ledger.retains(cd,now)||party!=null&&!party.same(authority.party(s,t))){revoke();return no(State.UNKNOWN);}
            if(!miss&&groundPct>0&&!diglettBank.consume(dig,s,t)){revoke();return no(State.UNKNOWN);}
            if(!miss&&flash!=null&&factor==10800&&!vulpixBank.consume(flash,s,t)){revoke();return no(State.UNKNOWN);}
            if(!miss&&sand!=null&&!trapBank.settle(sand,s,field,t)){revoke();return no(State.UNKNOWN);}
            if(!miss&&k==Skill.LEECH_LIFE&&!leech(s,a,p,t)){revoke();return no(State.UNKNOWN);}
            if(k==Skill.PECK&&(torchicBank==null||authority.torchic(s,t)!=torchicBank||!torchicBank.completePeck(s,cue,a.id,c.e,field,!miss,t))){revoke();return no(State.UNKNOWN);}
            if(!miss&&k==Skill.PECK&&(torchicBank==null||authority.torchic(s,t)!=torchicBank||!torchicBank.earn(s,a.id,c.e,field,castEye.distance2(c.at),t))){revoke();return no(State.UNKNOWN);}
            if(!miss&&k.family==Family.POLIWAG&&(poliwagBank==null||authority.poliwag(s,t)!=poliwagBank||!poliwagBank.hit(s,a.id,c.e,field,k==Skill.POUND?NativePoliwagEddy.Band.POUND:NativePoliwagEddy.Band.WATER_GUN,castEye.distance2(c.at),t))){revoke();return no(State.UNKNOWN);}
            if(!miss&&dune!=null&&!sandileBank.settle(dune,s,field,t)){revoke();return no(State.UNKNOWN);}
            if(k==Skill.CINDER_SHOT){
                if(!authority.retainedRecovery(s,a,recoveryToken,recover,t)||!strideBank.still(stride,s,t)||stride.active(t)&&!strideBank.consume(stride,s,t)){revoke();return no(State.UNKNOWN);}
            }
            if(!miss&&bonus>0){
                if(party.solo){
                    var cueCd=ledger.reserve(owner,s.root,SouthernDirectCooldownLedger.Lane.PACK_CUE,now);
                    if(cueCd==null||!ledger.retains(cueCd,now)){revoke();return no(State.UNKNOWN);}
                }
                if(!pack.consume(bonus,t,party.solo)){revoke();return no(State.UNKNOWN);}
            }
            if(!miss&&(k==Skill.SCENT||k==Skill.CALL)){
                clearMark();
                if(wild(c.e)&&after.worldHealth()>0){mark=new Mark(c,k,t+(k==Skill.SCENT?140:100));if(k==Skill.CALL){packParty=party;callField=field.fieldKey();pack.called(t);}}
            }
            if(!miss&&after.worldHealth()==0&&mark!=null&&mark.target.e==c.e)clearMark();
            if(!miss&&k==Skill.LEAF_DART){
                if(grainBank==null||authority.grains(s,t)!=grainBank||!grainBank.earnField(s,actor,world,ledger,c.e,field,t)){revoke();return no(State.UNKNOWN);}
            }
            return new Result(miss?State.CONSUMED:State.HIT,pct,mark!=null,control);
        }catch(IOException|RuntimeException|LinkageError ex){revoke();return no(State.UNKNOWN);}finally{busy=false;connection=null;}}
    int due(Object cue){return server!=null&&!retired&&server.method_18854()&&pending!=null&&pending.cue==cue?pending.due:-1;}
    void revoke(){if(server!=null&&server.method_18854()){retired=true;clear();}}

    boolean boundTo(MinecraftServer s,class_3218 w,class_3222 p){return !retired&&server!=null&&server==s&&world==w&&actor==p;}
}
