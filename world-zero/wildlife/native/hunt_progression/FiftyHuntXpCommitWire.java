package origins.huntxp;
import java.util.stream.Collectors;
/** Exact independent stage33 canonical wire; native save and mirror proofs required. */
final class FiftyHuntXpCommitWire {
    static String id(java.util.UUID u){return u.toString().replace("-","");}
    static String payload(FiftyHuntXpPersistentProfile p,String fileSha){
        if(p==null||!p.valid()||p.dungeonReward()||p.migration()||p.selected()||!FiftyHuntXpPersistentProfile.hex(fileSha))throw new IllegalArgumentException("invalid exact stage33 proof");
        return String.join("|","ORIGINS/FIFTY-HUNT-XP/1",p.geometry(),p.stage(),p.packset(),p.policy(),id(p.deployment()),id(p.world()),p.claim(),p.terminal(),p.slot(),Long.toString(p.generation()),id(p.owner()),id(p.session()),Integer.toString(p.realm()),Integer.toString(p.role()),Integer.toString(p.previousXp()),Integer.toString(p.previousLevel()),Integer.toString(p.previousPoints()),Integer.toString(p.xp()),Integer.toString(p.level()),Integer.toString(p.points()),Long.toString(p.revision()),Integer.toString(p.milestones()),p.talents().stream().map(Object::toString).collect(Collectors.joining(",")),p.outcome(),fileSha);
    }
    static HuntXpCommitWire.Wire sign(FiftyHuntXpNativeSave.DurableProof durable,FiftyHuntXpScoreMirror.MirrorProof mirror,byte[] key)throws java.security.GeneralSecurityException {
        if(durable==null||mirror==null||!mirror.exact(durable))return null;String p=payload(durable.mark(),durable.playerFileSha());return new HuntXpCommitWire.Wire(p,HuntXpCommitWire.mac(p,key));
    }
}
