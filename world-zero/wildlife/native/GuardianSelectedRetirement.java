package origins.nativeproof;
import com.cobblemon.mod.common.battles.BattleRegistry;
import java.util.*;
import net.minecraft.*;

/** Explicit failed selected dungeon cleanup. Only own exact native entities,
 * never an unrelated wild. Force real native save then independent stopped
 * world snapshot absence; native token alone cannot release original seats. */
final class GuardianSelectedRetirement {
    static final String DOMAIN="ORIGINS-STAGE33-SELECTED-GUARDIAN-RETIRE-FLUSH-V1";
    interface Host{
        default boolean approvedFailure(GuardianSelectedSpawnHost.Bound b,String reason,long now){return false;}
        default boolean approvedAbandon(GuardianSelectedBattleSession.Terminal terminal,long deadline,long now){return false;}
        default String safeOriginalSeatsProof(GuardianSelectedSpawnHost.Bound b,long now){return null;}
        default UUID independentlyReviewedBoot(class_3218 w){return null;}
    }
    static final class Flush{
        private final Map<String,Object> frozen;
        private Flush(Map<String,Object> v){frozen=Map.copyOf(v);}
        byte[] raw(){return Stage33PairGuardianEventExporter.canonical(List.of(DOMAIN,new TreeMap<>(frozen)));}
        String seal(byte[] independentKey){return independentKey!=null&&independentKey.length==32&&!Arrays.equals(independentKey,new byte[32])?GuardianMultiReviewReceipt.mac(independentKey,raw()):null;}
    }
    static Flush retire(boolean explicit,class_3218 w,GuardianSelectedSpawnHost.Bound b,String reason,Host h){
        return retireInternal(explicit,w,b,reason,h,null,-1);
    }
    static Flush abandon(boolean explicit,class_3218 w,GuardianSelectedBattleSession.Terminal terminal,long deadline,Host h){return terminal==null?null:retireInternal(explicit,w,terminal.bound(),"return-window-expired",h,terminal,deadline);}
    private static boolean approved(Host h,GuardianSelectedSpawnHost.Bound b,String reason,GuardianSelectedBattleSession.Terminal terminal,long deadline,long now){return terminal==null?h.approvedFailure(b,reason,now):terminal.bound()==b&&deadline>terminal.tick()&&now>=deadline&&h.approvedAbandon(terminal,deadline,now);}
    private static Flush retireInternal(boolean explicit,class_3218 w,GuardianSelectedSpawnHost.Bound b,String reason,Host h,GuardianSelectedBattleSession.Terminal terminal,long deadline){
        if(!explicit||w==null||b==null||h==null||(terminal==null?!Set.of("cancelled","loss","fled","disconnect","uncertain-cleanup").contains(reason):!"return-window-expired".equals(reason))||!Stage33ReturnEventExporter.context(w))return null;
        try{
            long removed=w.method_8510();var permit=b.prepared().permit();var boot=h.independentlyReviewedBoot(w);
            if(boot==null||!FiftyRegionalAdmission.real(boot)||!approved(h,b,reason,terminal,deadline,removed))return null;
            var safe=h.safeOriginalSeatsProof(b,removed);if(!FiftyRegionalAdmission.digest(safe))return null;
            for(var a:b.actors())if(BattleRegistry.getBattleByParticipatingPlayer(a)!=null)return null;
            var originals=new ArrayList<GuardianSelectedIdleAbsence.Original>();for(int i=0;i<b.entities().size();i++){var e=b.entities().get(i);var id=b.prepared().identities().get(i);originals.add(new GuardianSelectedIdleAbsence.Original(e,id.entity(),id.pokemon()));}
            var ids=GuardianSelectedIdleAbsence.identities(originals);
            if(ids==null||!GuardianSelectedIdleAbsence.remove(w,originals)||!approved(h,b,reason,terminal,deadline,removed)||!safe.equals(h.safeOriginalSeatsProof(b,removed)))return null;
            if(!GuardianSelectedIdleAbsence.flush(w,ids))return null;
            long saved=w.method_8510();if(saved<removed||!GuardianSelectedIdleAbsence.absent(w,ids)||!approved(h,b,reason,terminal,deadline,saved)||!safe.equals(h.safeOriginalSeatsProof(b,saved))||!boot.equals(h.independentlyReviewedBoot(w)))return null;
            var v=new TreeMap<String,Object>();v.put("scope",new TreeMap<>(permit.scope()));v.put("run",permit.run());v.put("nonce",Stage33SoloGuardianEventExporter.hex(permit.nonce()));v.put("permitSha",permit.permitSha());v.put("reason",reason);v.put("seats",permit.seats().stream().map(s->List.of(Stage33SoloGuardianEventExporter.hex(s.actor()),Stage33SoloGuardianEventExporter.hex(s.session()),Stage33SoloGuardianEventExporter.hex(s.lead()))).toList());v.put("specimens",b.prepared().identities().stream().map(i->List.of(Stage33SoloGuardianEventExporter.hex(i.entity()),Stage33SoloGuardianEventExporter.hex(i.pokemon()))).toList());v.put("removed",removed);v.put("saved",saved);v.put("boot",Stage33SoloGuardianEventExporter.hex(boot));v.put("safeOriginalSeatsSha",safe);if(terminal!=null){v.put("terminalSha",terminal.digest());v.put("terminalTick",terminal.tick());v.put("deadline",deadline);}return new Flush(v);
        }catch(RuntimeException|LinkageError denied){return null;}
    }
}
