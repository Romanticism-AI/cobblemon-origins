package origins.equipment;

import java.io.ByteArrayOutputStream;
import java.io.DataOutputStream;
import java.security.PublicKey;
import java.security.Signature;
import java.util.Arrays;
import java.util.UUID;

/** Closed authority boundary for the distinct combined 376 visual profile.
 * Separate configured Ed25519 keys must attest current resource acceptance, registry revision,
 * and exact title appearance; no source-local provider, client assertion, or title migration. */
final class Stage33CompleteVisualAuthority {
    private Stage33CompleteVisualAuthority(){}
    enum Signer { RESOURCE, REGISTRY, TITLE }
    record Keys(PublicKey resource,PublicKey registry,PublicKey title){
        boolean valid(){return key(resource)&&key(registry)&&key(title)&&
            !Arrays.equals(resource.getEncoded(),registry.getEncoded())&&!Arrays.equals(resource.getEncoded(),title.getEncoded())&&!Arrays.equals(registry.getEncoded(),title.getEncoded());}
        private static boolean key(PublicKey k){return k!=null&&(k.getAlgorithm().equalsIgnoreCase("Ed25519")||k.getAlgorithm().equalsIgnoreCase("EdDSA"))&&k.getEncoded()!=null&&k.getEncoded().length>0;}
    }
    record Signed(Stage33BasicVisualStackFactory.Witness witness,int grade,byte[] resourceSignature,byte[] registrySignature,byte[] titleSignature){
        Signed{resourceSignature=copy(resourceSignature);registrySignature=copy(registrySignature);titleSignature=copy(titleSignature);}
        private static byte[] copy(byte[] s){return s==null?null:s.clone();}
        @Override public byte[] resourceSignature(){return copy(resourceSignature);}
        @Override public byte[] registrySignature(){return copy(registrySignature);}
        @Override public byte[] titleSignature(){return copy(titleSignature);}
    }
    interface Proof{Signed current(UUID owner,UUID session,UUID serial,String item,int grade,long epoch);}
    /** Canonical format for independent configured signers; the exact in-process registry object is
     * additionally checked at the seat boundary and is never accepted from serialized client data. */
    static byte[] canonical(Signer signer,Stage33BasicVisualStackFactory.Witness w,int grade)throws Exception{
        if(signer==null||w==null||grade<1||grade>3||w.owner()==null||w.session()==null||w.serial()==null||w.item()==null||w.profile()==null||w.itemPack()==null||w.wearableResource()==null||w.wearableData()==null)throw new IllegalArgumentException("incomplete signed visual authority");
        var bytes=new ByteArrayOutputStream();try(var d=new DataOutputStream(bytes)){
            d.writeUTF("origins/stage33-complete-visual-authority/1");d.writeUTF(signer.name());d.writeUTF(w.owner().toString());d.writeUTF(w.session().toString());d.writeUTF(w.serial().toString());d.writeUTF(w.item());d.writeInt(grade);d.writeLong(w.epoch());d.writeLong(w.registryRevision());d.writeUTF(w.profile());d.writeUTF(w.itemPack());d.writeUTF(w.wearableResource());d.writeUTF(w.wearableData());d.writeBoolean(w.nativeAuthenticated());d.writeBoolean(w.resourcesAccepted());d.writeBoolean(w.registryDataMounted());d.writeBoolean(w.titleAppearanceApproved());
        }return bytes.toByteArray();
    }
    private static boolean verify(PublicKey key,Signer signer,Stage33BasicVisualStackFactory.Witness w,int grade,byte[] raw)throws Exception{
        if(raw==null||raw.length!=64)return false;var verifier=Signature.getInstance("Ed25519");verifier.initVerify(key);verifier.update(canonical(signer,w,grade));return verifier.verify(raw);
    }
    static Stage33BasicVisualStackFactory.Witness verified(Keys keys,Signed signed,int grade){
        if(keys==null||!keys.valid()||signed==null||signed.grade()!=grade)return null;var w=signed.witness();
        try{return verify(keys.resource(),Signer.RESOURCE,w,grade,signed.resourceSignature())&&verify(keys.registry(),Signer.REGISTRY,w,grade,signed.registrySignature())&&verify(keys.title(),Signer.TITLE,w,grade,signed.titleSignature())?w:null;}
        catch(Exception refused){return null;}
    }
}
