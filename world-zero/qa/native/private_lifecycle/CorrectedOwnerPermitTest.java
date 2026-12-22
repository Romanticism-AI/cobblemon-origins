package origins.qa.lifecycle;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.*;
final class CorrectedOwnerPermitTest{
 static UUID u(int n){return new UUID(0,n);}
 static void need(boolean c){if(!c)throw new AssertionError();}
 static byte[] seal(byte[] raw,String domain,SecretKeySpec key)throws Exception{var m=Mac.getInstance("HmacSHA256");m.init(key);m.update(domain.getBytes(StandardCharsets.US_ASCII));return m.doFinal(raw);}
 public static void main(String[] args)throws Exception{
  byte[] k=new byte[32];Arrays.fill(k,(byte)4);var key=new SecretKeySpec(k,"HmacSHA256");long tick=1L<<33;
  var g=CorrectedOwnerPermit.GEOMETRY.get(CorrectedOwnerPermit.WOODLAND);var p=new CorrectedOwnerPermit.Plan(CorrectedOwnerPermit.WOODLAND,g,CorrectedOwnerPermit.PACKSET,u(1),u(2),u(3),u(4),u(5),"ORIGIN",1,tick,tick+30,"a".repeat(64));
  var q=new CorrectedOwnerPermit.Permit(p,"STARTED",tick+1,null);var raw=q.canonical();
  if(args.length==1&&args[0].equals("--wire")){System.out.println(new String(raw,StandardCharsets.US_ASCII));System.out.println(HexFormat.of().formatHex(seal(raw,CorrectedOwnerPermit.SCHEMA+"\0PERMIT\0",key)));return;}
  need(q.equals(CorrectedOwnerPermit.verify(raw,seal(raw,CorrectedOwnerPermit.SCHEMA+"\0PERMIT\0",key),key)));
  need(CorrectedOwnerPermit.verify(raw,seal(raw,Stage33OwnerPermit.SCHEMA+"\0PERMIT\0",key),key)==null);
  need(Stage33OwnerPermit.verify(raw,seal(raw,Stage33OwnerPermit.SCHEMA+"\0PERMIT\0",key),key)==null);
  var wrong=new CorrectedOwnerPermit.Plan(CorrectedOwnerPermit.PITH,g,CorrectedOwnerPermit.PACKSET,u(1),u(2),u(3),u(4),u(5),"ORIGIN",1,tick,tick+30,"a".repeat(64));need(!wrong.valid());
  var scope=new CorrectedNativeOwnerFence.Scope(u(1),u(2),CorrectedOwnerPermit.WOODLAND,g,CorrectedOwnerPermit.PACKSET,"b".repeat(64));need(scope.valid());
  var kp=KeyPairGenerator.getInstance("Ed25519").generateKeyPair();var payload=CorrectedNativeOwnerFence.activationPayload(scope,"c".repeat(64),"d".repeat(64),100,130);var sig=Signature.getInstance("Ed25519");sig.initSign(kp.getPrivate());sig.update(payload);byte[] signed=sig.sign();
  need(CorrectedNativeOwnerFence.signature(payload,signed,kp.getPublic().getEncoded()));payload[2]^=1;need(!CorrectedNativeOwnerFence.signature(payload,signed,kp.getPublic().getEncoded()));
  need(CorrectedNativeOwnerFence.candidate(false,null,null,null,null,null,null,null,null,0,0)==null);
  System.out.println("PASS corrected owner permits separate stage/geometry/packset, legacy refusal, independent activation signature and OFF factory");
 }
}
