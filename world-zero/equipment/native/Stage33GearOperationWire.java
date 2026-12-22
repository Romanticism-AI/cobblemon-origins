package origins.equipment;

import com.google.gson.Gson;
import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;

/** Canonical wire from the opaque saved native proof, not from packet claims. */
final class Stage33GearOperationWire {
    static final String SCHEMA="origins/stage33-gear-operation/1";
    private static final byte[] DOMAIN=(SCHEMA+"\0").getBytes(StandardCharsets.US_ASCII);
    private static final Gson GSON=new Gson();
    private static TreeMap<String,Object> fields(Stage33GearOperationReceipt.Mark m){
        if(!Stage33GearOperationReceipt.valid(m))throw new IllegalArgumentException("invalid gear mark");
        var s=m.scope();var v=m.move();var fields=new TreeMap<String,Object>();
        fields.put("schema",SCHEMA);fields.put("owner",s.owner().toString());fields.put("session",s.session().toString());
        fields.put("world",s.world().toString());fields.put("deployment",s.deployment().toString());fields.put("nonce",s.nonce().toString());
        fields.put("stage",s.stage());fields.put("geometry",s.geometry());fields.put("slot",v.slot());fields.put("bag",v.bag());
        fields.put("selected",v.selected());fields.put("equip",v.equip());fields.put("instance",v.instance().toString());fields.put("epoch",v.epoch());
        fields.put("revision",v.revision());fields.put("tick",v.tick());fields.put("before",v.before());fields.put("after",v.after());return fields;
    }
    static byte[] planCanonical(Stage33GearOperationReceipt.Mark m){return GSON.toJson(fields(m)).getBytes(StandardCharsets.US_ASCII);}
    static byte[] fixture(Stage33GearOperationReceipt.Mark m,String file){
        if(!Stage33GearOperationReceipt.hash(file))throw new IllegalArgumentException("invalid gear proof");
        var f=fields(m);f.put("nativeFileSha",file);return GSON.toJson(f).getBytes(StandardCharsets.US_ASCII);
    }
    static byte[] committedFixture(Stage33GearOperationReceipt.Mark m,String file,long committedTick){
        if(!Stage33GearOperationReceipt.hash(file)||committedTick<m.move().tick()||committedTick-m.move().tick()>40)throw new IllegalArgumentException("invalid actual gear commit clock");
        var f=fields(m);f.put("nativeFileSha",file);f.put("committedTick",committedTick);return GSON.toJson(f).getBytes(StandardCharsets.US_ASCII);
    }
    static byte[] payload(Stage33GearNativeWriter.Proof proof){
        if(proof==null)throw new IllegalArgumentException("actual native file proof required");return committedFixture(proof.mark(),proof.fileSha(),proof.committedTick());
    }
    static byte[] seal(Stage33GearNativeWriter.Proof proof,SecretKey key)throws Exception{
        if(key==null||!"HmacSHA256".equals(key.getAlgorithm())||key.getEncoded()==null||key.getEncoded().length!=32)throw new IllegalArgumentException("independent gear receipt key required");
        var signer=Mac.getInstance("HmacSHA256");signer.init(key);signer.update(DOMAIN);return signer.doFinal(payload(proof));
    }
    private Stage33GearOperationWire(){}
}
