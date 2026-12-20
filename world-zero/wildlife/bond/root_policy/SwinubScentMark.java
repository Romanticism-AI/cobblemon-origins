package origins.partybond.root;

import java.io.IOException;
import java.nio.file.Path;
import java.util.UUID;
import static origins.partybond.root.RootBondPolicy.*;
import static origins.partybond.root.PidgeyKeenEye.Body;
import static origins.partybond.root.PidgeyKeenEye.V;

/** Private F028 personal Scent Mark. Does not apply damage, stats, glowing, or equipment writes. */
final class SwinubScentMark {
    private static final String SOURCE="4c547803542a6755e661988d5627c7a778b4af85e32e0339c338b653432484b2";
    static final String GREAVES="origins_signature:f028/trackplate_greaves";
    enum Affinity { ICE, GROUND, OTHER }
    enum Outcome { OFF, INVALID, REPLAY, REFUSED, COOLDOWN, NO_MARK, MARKED, VISIBLE }
    /** Exact reviewed sidegrade; no downstream power or cooldown has been approved. */
    enum Shape {
        BASE(12,120), SHORT_SCENT(10,160);
        final int range,ticks;
        Shape(int range,int ticks){this.range=range;this.ticks=ticks;}
    }
    /** Profile and slot data come from an authenticated, current authority; never a capability passed by input. */
    record Feet(String itemKey,UUID instance,UUID generation,UUID owner,Object nativeStack,int quality) {}
    /** Expected trusted adapter: independently resolve live root, role, affinity, feet read and loaded collider ray.
     * feetKnown permits a confirmed empty/unrelated slot but never an unavailable authority.
     * equipmentAuthority is the current independent authorization of this exact issued/owned item and binding.
     */
    record Frame(Read root,PlayerClass role,Affinity affinity,UUID bondedPokemon,Object activeBond,Object profileRevision,boolean speciesAuthorized,
                 Object encounter,Object target,UUID targetId,V eye,V contact,Body body,
                 boolean controlledLivingHostile,boolean loaded,boolean rayClear,
                 boolean feetKnown,Feet feet,boolean equipmentAuthority) {}
    interface Authority { Frame current(UUID account,int tick); }
    record Result(Outcome outcome,Shape shape,int expiresAt) {}
    private record Mark(Frame frame,Shape shape,int expiresAt) {}

    private final RootBondPolicy roots;
    private final Object server;
    private final UUID account;
    private final Authority authority;
    private final int pendingCooldownTicks;
    private final Thread worker=Thread.currentThread();
    private boolean revoked,reading;
    private int lastTick=-1,lastAcceptedCastTick=-1,readyAt;
    private long sequence=-1;
    private Mark mark;

    private SwinubScentMark(RootBondPolicy roots,Object server,UUID account,Authority authority,int pendingCooldownTicks){
        this.roots=roots;this.server=server;this.account=account;this.authority=authority;
        this.pendingCooldownTicks=pendingCooldownTicks;
    }
    static SwinubScentMark candidateOnly(boolean enabled,RootBondPolicy roots,Object server,UUID account,
                                       Authority authority,int pendingCooldownTicks,Path catalog)throws IOException {
        if(!enabled)return new SwinubScentMark(null,null,null,null,0);
        if(roots==null||server==null||!real(account)||authority==null||catalog==null
            ||pendingCooldownTicks<0||pendingCooldownTicks>400)throw new IllegalArgumentException("invalid F028 scope");
        if(!SOURCE.equals(RootBondPolicy.digest(catalog)))throw new IOException("unreviewed F028 catalog");
        return new SwinubScentMark(roots,server,account,authority,pendingCooldownTicks);
    }
    private static boolean real(UUID id){return id!=null&&!id.equals(new UUID(0,0));}
    private Shape shape(Frame f,int tick){
        if(f==null||f.root==null||f.root.server()!=server||!account.equals(f.root.account())
            ||f.role!=PlayerClass.HUNTER||(f.affinity!=Affinity.ICE&&f.affinity!=Affinity.GROUND)
            ||!f.speciesAuthorized||f.profileRevision==null||!real(f.bondedPokemon)||f.activeBond==null||f.encounter==null||f.target==null||!real(f.targetId)
            ||f.target==f.root.player()||f.target==f.root.pokemon()
            ||f.targetId.equals(account)||f.targetId.equals(f.bondedPokemon)
            ||!f.controlledLivingHostile||!f.loaded||!f.rayClear||f.eye==null||!f.eye.valid()
            ||f.body==null||!f.body.includes(f.contact)||!f.feetKnown
            ||!"cobblemon:swinub".equals(f.root.species()))return null;
        var eligibility=roots.assess(f.role,tick,f.bondedPokemon,f.root,f.root);
        if(eligibility.reason()!=Reason.BASE_ELIGIBLE||!"F028".equals(eligibility.family()))return null;
        if(f.feet==null||!GREAVES.equals(f.feet.itemKey))return Shape.BASE;
        var g=f.feet;
        return f.equipmentAuthority&&real(g.instance)&&real(g.generation)&&account.equals(g.owner)
            &&g.nativeStack!=null&&g.quality==1?Shape.SHORT_SCENT:null;
    }
    private static boolean sameFeet(Feet a,Feet b){
        if(a==null||b==null)return a==b;
        return a.equals(b)&&a.nativeStack==b.nativeStack;
    }
    private static boolean closeScope(Frame a,Frame b){
        return a.root.world()==b.root.world()&&a.root.player()==b.root.player()&&a.root.session()==b.root.session()
            &&a.root.party()==b.root.party()&&a.root.pokemon()==b.root.pokemon()
            &&a.bondedPokemon.equals(b.bondedPokemon)&&a.activeBond==b.activeBond&&a.profileRevision==b.profileRevision&&a.affinity==b.affinity
            &&a.encounter==b.encounter&&a.target==b.target&&a.targetId.equals(b.targetId);
    }
    private static Result no(Outcome outcome){return new Result(outcome,null,-1);}
    Result cast(long event,int tick){return resolve(event,tick,true);}
    Result visibleMark(long event,int tick){return resolve(event,tick,false);}
    private Result resolve(long event,int tick,boolean cast){
        if(roots==null||revoked||reading||Thread.currentThread()!=worker)return no(Outcome.OFF);
        if(tick<0||tick<lastTick||tick>Integer.MAX_VALUE-Math.max(160,pendingCooldownTicks))return no(Outcome.INVALID);
        if(event<0||event<=sequence)return no(Outcome.REPLAY);
        lastTick=tick;sequence=event;
        // Keep the original mark; distinct request serials in its same application tick cannot replace it.
        if(cast&&tick==lastAcceptedCastTick)return no(Outcome.REPLAY);
        if(mark!=null&&tick>=mark.expiresAt)mark=null;
        Frame a,b;
        reading=true;
        try{a=authority.current(account,tick);b=authority.current(account,tick);}
        catch(RuntimeException unavailable){mark=null;return no(Outcome.REFUSED);}
        finally{reading=false;}
        if(revoked)return no(Outcome.OFF);
        Shape s=shape(a,tick);
        if(s==null||shape(b,tick)!=s||!a.root.same(b.root)||!closeScope(a,b)
            ||!a.eye.equals(b.eye)||!a.contact.equals(b.contact)||!a.body.equals(b.body)
            ||!sameFeet(a.feet,b.feet)||a.equipmentAuthority!=b.equipmentAuthority){
            mark=null;return no(Outcome.REFUSED);
        }
        if(mark!=null&&(s!=mark.shape||!closeScope(mark.frame,b)
            ||(s==Shape.SHORT_SCENT&&!sameFeet(mark.frame.feet,b.feet))))mark=null;
        if(b.eye.distance2(b.contact)>s.range*s.range)return no(Outcome.REFUSED);
        if(cast){
            if(tick<readyAt)return no(Outcome.COOLDOWN);
            mark=new Mark(b,s,tick+s.ticks);lastAcceptedCastTick=tick;readyAt=tick+pendingCooldownTicks;
        }
        if(mark==null)return no(Outcome.NO_MARK);
        return new Result(cast?Outcome.MARKED:Outcome.VISIBLE,mark.shape,mark.expiresAt);
    }
    void revoke(){if(Thread.currentThread()==worker){revoked=true;mark=null;}}
}
