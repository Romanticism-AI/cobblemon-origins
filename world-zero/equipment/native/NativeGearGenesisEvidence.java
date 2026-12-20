package origins.equipment;

import java.util.UUID;
import java.util.function.IntFunction;
import java.util.regex.Pattern;
import net.minecraft.class_1799;
import net.minecraft.class_7225;

/** Read-only candidate. A host must independently verify the payment and primary committed player record. */
final class NativeGearGenesisEvidence {
    private static final Pattern HASH=Pattern.compile("[0-9a-f]{64}");

    record Intent(UUID world, UUID owner, UUID serial, UUID payment, UUID session,
                  long preRecordGeneration, String preRecordDigest, String expectedFingerprint, int slot) {}
    record Commit(Intent intent, long recordGeneration, String primaryDigest,
                  String receiptFingerprint, int slot, long epoch) {}
    record Observation(Commit commit, NativeEquipmentEvidence.CustodyWitness item) {}

    interface UnregisteredHost {
        // All three must derive from closed, independent authoritative state.
        // NONE is returned for unknown save outcomes, old fallback, failed payment,
        // temporary data, or an unconfirmed/non-primary player record.
        Intent durablePaidIntent(UUID world, UUID serial);
        Commit durablePrimaryCommit(UUID world, UUID serial);
        IntFunction<class_1799> copyPrimarySlots(Commit confirmed);
        class_1799 copyTrustedIssuanceReference(Intent confirmed);
    }

    private NativeGearGenesisEvidence(){}
    private static boolean hash(String value){return value!=null&&HASH.matcher(value).matches();}
    private static boolean uuid(UUID id){return id!=null&&(id.getMostSignificantBits()!=0||id.getLeastSignificantBits()!=0);}
    private static boolean valid(Intent i,UUID world,UUID serial){
        return i!=null&&world.equals(i.world())&&serial.equals(i.serial())&&uuid(i.owner())&&uuid(i.payment())&&uuid(i.session())
            &&i.preRecordGeneration()>=0&&i.preRecordGeneration()<Long.MAX_VALUE&&hash(i.preRecordDigest())
            &&hash(i.expectedFingerprint())&&i.slot()>=0&&i.slot()<36;
    }

    static Observation inspect(UnregisteredHost host,UUID world,UUID serial,class_7225.class_7874 registry){
        if(host==null||!uuid(world)||!uuid(serial)||registry==null)return null;
        try {
            var intent=host.durablePaidIntent(world,serial);
            if(!valid(intent,world,serial))return null;
            var c=host.durablePrimaryCommit(world,serial);
            if(c==null||!intent.equals(c.intent())||c.slot()!=intent.slot()||c.epoch()!=1
               ||c.recordGeneration()!=intent.preRecordGeneration()+1||!hash(c.primaryDigest())
               ||c.primaryDigest().equals(intent.preRecordDigest())
               ||!intent.expectedFingerprint().equals(c.receiptFingerprint()))return null;
            var slots=host.copyPrimarySlots(c);
            var reference=host.copyTrustedIssuanceReference(intent);
            var evidence=NativeEquipmentEvidence.observeCustody(slots,intent.owner(),serial,1,reference,registry);
            if(evidence==null||evidence.evidence().inventoryIndex()!=intent.slot()
                ||!intent.expectedFingerprint().equals(evidence.evidence().identityEvidence()))return null;
            if(!intent.equals(host.durablePaidIntent(world,serial))||!c.equals(host.durablePrimaryCommit(world,serial)))return null;
            return new Observation(c,evidence);
        } catch(RuntimeException|LinkageError refused){return null;}
    }
}
