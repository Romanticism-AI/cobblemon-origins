package origins.partybond.root;

import java.math.BigInteger;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.*;
import javax.crypto.Mac;
import javax.crypto.SecretKey;
import javax.crypto.spec.SecretKeySpec;
import com.cobblemon.mod.common.api.types.ElementalType;

/** Candidate cap/element policy. Cap bytes exactly match reviewed affinity_deck.py; element
 * selection is a separately domain-bound policy over actual native types of the owned standard specimen.
 * No default balance floor or shipped deployment key.
 */
final class CorrectedBondDeck {
 private static final byte[] DOMAIN="ORIGINS/affinity/base-families/v1\0".getBytes(StandardCharsets.US_ASCII);
 private static final byte[] TYPE_DOMAIN="ORIGINS/affinity/native-specimen-type/v1\0".getBytes(StandardCharsets.US_ASCII);
 private static final BigInteger SPACE=BigInteger.ONE.shiftLeft(64);
 private final SecretKey key;private final int base;
 record Affinity(int cap,ElementalType type,String name){boolean valid(){return cap>=1&&cap<=100&&type!=null&&name!=null&&name.matches("[a-z]{2,20}")&&name.equals(type.getName().toLowerCase(Locale.ROOT));}}
 CorrectedBondDeck(SecretKey k,int floor){
  if(k==null||!"HmacSHA256".equals(k.getAlgorithm())||k.getEncoded()==null||k.getEncoded().length!=32||floor<1||floor>99)throw new IllegalArgumentException("exact private affinity deployment key/floor required");
  var value=k.getEncoded();var distinct=new HashSet<Byte>();for(byte b:value)distinct.add(b);if(distinct.size()<16)throw new IllegalArgumentException("private seed entropy invariant");
  key=new SecretKeySpec(value,"HmacSHA256");base=floor;
 }
 private static boolean real(UUID x){return x!=null&&!x.equals(new UUID(0,0));}
 private static byte[] uuid(UUID value){return ByteBuffer.allocate(16).putLong(value.getMostSignificantBits()).putLong(value.getLeastSignificantBits()).array();}
 private static byte[] join(byte[]... values){int n=0;for(var x:values)n+=x.length;var b=ByteBuffer.allocate(n);for(var x:values)b.put(x);return b.array();}
 private static byte[] ascii(String x){return x.getBytes(StandardCharsets.US_ASCII);}
 private int uniform(byte[] domain,int n){if(n<1||n>100)throw new IllegalArgumentException("invalid affinity bucket");var size=BigInteger.valueOf(n);var limit=SPACE.divide(size).multiply(size);
  try{var mac=Mac.getInstance("HmacSHA256");mac.init(key);for(int i=0;i<1024;i++){mac.update(domain);var value=mac.doFinal(new byte[]{(byte)(i>>>8),(byte)i});var word=new BigInteger(1,Arrays.copyOf(value,8));if(word.compareTo(limit)<0)return word.mod(size).intValueExact();}}catch(java.security.GeneralSecurityException unavailable){throw new IllegalStateException("affinity signer unavailable",unavailable);}throw new IllegalStateException("affinity bucket unavailable");}
 String perfect(UUID owner){if(!real(owner))throw new IllegalArgumentException("actual owner required");return String.format(Locale.ROOT,"F%03d",1+uniform(join(DOMAIN,uuid(owner),ascii("perfect")),90));}
 int cap(UUID owner,String family){if(!real(owner)||family==null||!Objects.equals(CorrectedCombatRoster.canonical(family),family))throw new IllegalArgumentException("exact owner/family required");if(family.equals(perfect(owner)))return 100;return base+uniform(join(DOMAIN,uuid(owner),ascii("cap/"+family)),100-base);}
 int typeIndex(UUID owner,String family,UUID specimen,int choices){if(!real(owner)||!real(specimen)||family==null||!Objects.equals(CorrectedCombatRoster.canonical(family),family)||choices<1||choices>2)throw new IllegalArgumentException("exact native specimen/type count required");return uniform(join(TYPE_DOMAIN,uuid(owner),ascii(family),uuid(specimen)),choices);}
 Affinity derive(UUID owner,String family,UUID specimen,ElementalType primary,ElementalType secondary){if(primary==null||secondary==primary)return null;int index=typeIndex(owner,family,specimen,secondary==null?1:2);var type=index==0?primary:secondary;var a=new Affinity(cap(owner,family),type,type.getName().toLowerCase(Locale.ROOT));return a.valid()?a:null;}
}
