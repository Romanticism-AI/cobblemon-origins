package origins.partybond.root;
import java.io.IOException;
import java.util.UUID;
import net.minecraft.class_3218;
import net.minecraft.class_3222;
import net.minecraft.server.MinecraftServer;
import static origins.partybond.root.NativeCroagunkPressureVent.*;
import static origins.partybond.root.CroagunkPressureVent.*;
/** OFF independent saved-world Pressure ICD and Vent cooldown, never reset by controller or specimen. */
final class NativeCroagunkCooldownCustody{
    private final MinecraftServer server;private final class_3218 world;private final class_3222 warrior;private final CroagunkCooldownLedger ledger;
    private NativeCroagunkCooldownCustody(MinecraftServer s,class_3218 w,class_3222 p,CroagunkCooldownLedger l){server=s;world=w;warrior=p;ledger=l;}
    static NativeCroagunkCooldownCustody candidateOnly(boolean enabled,MinecraftServer s,class_3218 w,class_3222 p,CroagunkCooldownLedger l,UUID worldId)throws IOException{
        if(!enabled)return new NativeCroagunkCooldownCustody(null,null,null,null);
        if(s==null||w==null||p==null||l==null||!l.boundWorld(worldId)||!s.method_18854()||w.method_8503()!=s||p.method_37908()!=w)
            throw new IOException("missing independent F039 saved-world ledger");
        return new NativeCroagunkCooldownCustody(s,w,p,l);
    }
    private boolean live(int t){return server!=null&&server.method_18854()&&server.method_3780()==t&&warrior.method_37908()==world&&warrior.method_5805()
        &&!warrior.method_31481()&&warrior.field_13987!=null&&warrior.field_13987.method_32311()==warrior&&server.method_3760().method_14602(warrior.method_5667())==warrior;}
    private static CroagunkCooldownLedger.Lane lane(boolean pressure){return pressure?CroagunkCooldownLedger.Lane.PRESSURE:CroagunkCooldownLedger.Lane.VENT;}
    boolean ready(Scope s,boolean pressure,int t){
        if(!live(t)||s==null||!s.valid())return false;try{return ledger.ready(warrior.method_5667(),lane(pressure),world.method_8510());}
        catch(IOException|RuntimeException denied){return false;}
    }
    Cooldown reservePressure(Scope s,Prior a,Prior b,int t,int until){
        if(a==null||b==null||a.cast()==null||b.cast()==null||a.cast().equals(b.cast())||a.originalOperation()==b.originalOperation()||a.skill()==b.skill()
            ||b.tick()!=t||b.tick()<a.tick()||b.tick()-a.tick()>PAIR)return null;
        return reserve(s,t,until,true,a.cast(),b.cast());
    }
    Cooldown reserveVent(Scope s,Action a,int t,int until){return a==null||a.cue()==null?null:reserve(s,t,until,false,null,null);}
    private Cooldown reserve(Scope s,int t,int until,boolean pressure,UUID a,UUID b){
        int cd=pressure?ICD:COOLDOWN;if(!live(t)||s==null||!s.valid()||t<0||t>Integer.MAX_VALUE-cd||until!=t+cd)return null;
        try{long saved=world.method_8510();var r=ledger.reserve(warrior.method_5667(),s.croagunk(),lane(pressure),saved);
            if(r==null||!live(t)||world.method_8510()!=saved||!ledger.retains(r,saved))return null;
            return new Cooldown(r,warrior.method_5667(),s.croagunk(),t,until,pressure,a,b);
        }catch(IOException|RuntimeException denied){return null;}
    }
    boolean retains(Cooldown receipt,int t){
        if(!live(t)||receipt==null||!(receipt.ledger() instanceof CroagunkCooldownLedger.Reservation r)||receipt.owner()==null
            ||!receipt.owner().equals(warrior.method_5667())||!r.owner().equals(receipt.owner())||!r.specimen().equals(receipt.croagunk())
            ||r.lane()!=lane(receipt.pressure())||!receipt.valid(receipt.owner(),receipt.croagunk(),receipt.tick(),receipt.pressure())
            ||t<receipt.tick()||t>=receipt.until())return false;
        try{return ledger.retains(r,world.method_8510());}catch(IOException|RuntimeException denied){return false;}
    }
    private static CroagunkCooldownLedger.Lane techniqueLane(NativeCroagunkDirectTechniques.Technique t){
        return t==NativeCroagunkDirectTechniques.Technique.DRAIN?CroagunkCooldownLedger.Lane.DRAIN:CroagunkCooldownLedger.Lane.SWEEP;
    }
    boolean readyTechnique(Scope s,NativeCroagunkDirectTechniques.Technique technique,int t){
        if(!live(t)||s==null||!s.valid()||technique==null)return false;
        try{return ledger.ready(warrior.method_5667(),techniqueLane(technique),world.method_8510());}catch(IOException|RuntimeException denied){return false;}
    }
    NativeCroagunkDirectTechniques.Cooldown reserveTechnique(Scope s,NativeCroagunkDirectTechniques.Action a,int t,int until){
        if(!live(t)||s==null||!s.valid()||a==null||a.cue()==null||a.technique()==null||t<0||t>Integer.MAX_VALUE-a.technique().cd||until!=t+a.technique().cd)return null;
        try{long saved=world.method_8510();var r=ledger.reserve(warrior.method_5667(),s.croagunk(),techniqueLane(a.technique()),saved);
            if(r==null||!live(t)||world.method_8510()!=saved||!ledger.retains(r,saved))return null;
            return new NativeCroagunkDirectTechniques.Cooldown(r,a.cue(),warrior.method_5667(),a.technique(),t,until);
        }catch(IOException|RuntimeException denied){return null;}
    }
    boolean retainsTechnique(NativeCroagunkDirectTechniques.Cooldown c,int t){
        if(!live(t)||c==null||!(c.ledger() instanceof CroagunkCooldownLedger.Reservation r)||c.owner()==null||!c.owner().equals(warrior.method_5667())
            ||!r.owner().equals(c.owner())||c.technique()==null||r.lane()!=techniqueLane(c.technique())||t<c.callbackTick()||t>=c.until())return false;
        try{return ledger.retains(r,world.method_8510());}catch(IOException|RuntimeException denied){return false;}
    }
}
