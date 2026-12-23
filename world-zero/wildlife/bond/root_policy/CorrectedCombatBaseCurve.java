package origins.partybond.root;

import java.nio.charset.StandardCharsets;
import java.nio.file.Path;
import java.nio.file.Files;
import java.nio.file.LinkOption;
import java.io.IOException;
import java.security.MessageDigest;
import java.util.*;

/** Explicit review-only common gear-neutral B/H curve in native field HP milli-units.
 * Ability coefficients and gear Spirit/Power/Healing modifiers are not included.
 */
final class CorrectedCombatBaseCurve {
 static final String PIN="4ef162d3051330a0d676602b3c903c33b329e2a02156663b62260c02c1a8bd8c";
 static final String STOCK_REVIEW_V2_PIN="335597d75c02531130f2c3f94e0bef672f1b7fa9c1eca8a405c581a570ab58de";
 record Value(int level,int milliB,int milliH){boolean valid(){return level>=1&&level<=10&&milliB>=1000&&milliB<=10_000&&milliH>=1000&&milliH<=10_000;}}
 private final List<Value> rows;private final String pin;
 private CorrectedCombatBaseCurve(List<Value> rows,String pin){this.rows=List.copyOf(rows);this.pin=pin;}
 String policySha(){return pin;}
 static CorrectedCombatBaseCurve readExact(Path path)throws IOException{return readExact(raw(path));}
 static CorrectedCombatBaseCurve readExactV2(Path path)throws IOException{return readExactV2(raw(path));}
 private static byte[] raw(Path path)throws IOException{
  if(path==null||!Files.isRegularFile(path,LinkOption.NOFOLLOW_LINKS))throw new IOException("exact unmounted combat curve required");
  byte[] raw;try(var in=Files.newInputStream(path,LinkOption.NOFOLLOW_LINKS)){raw=in.readNBytes(4097);}
  return raw;
 }
 static CorrectedCombatBaseCurve readExact(byte[] bytes)throws IOException{return parse(bytes,PIN);}
 static CorrectedCombatBaseCurve readExactV2(byte[] bytes)throws IOException{return parse(bytes,STOCK_REVIEW_V2_PIN);}
 private static CorrectedCombatBaseCurve parse(byte[] bytes,String pin)throws IOException{
  if(bytes==null)throw new IOException("missing exact base curve resource");byte[] raw=bytes.clone();
  try{if(raw.length>4096||!pin.equals(HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256").digest(raw))))throw new IOException("wrong B/H curve pin");}catch(java.security.NoSuchAlgorithmException e){throw new IOException("SHA-256 unavailable",e);}
  var text=new String(raw,StandardCharsets.US_ASCII).lines().toList();if(text.size()!=11||!text.getFirst().equals("level\tbaseB_milli_fieldHP\tbaseH_milli_fieldHP"))throw new IOException("wrong B/H curve shape");
  var rows=new ArrayList<Value>();try{for(int i=1;i<=10;i++){var fields=text.get(i).split("\t",-1);if(fields.length!=3)throw new IOException("wrong B/H row");var v=new Value(Integer.parseInt(fields[0]),Integer.parseInt(fields[1]),Integer.parseInt(fields[2]));if(!v.valid()||v.level!=i||i>1&&(v.milliB<=rows.getLast().milliB||v.milliH<=rows.getLast().milliH))throw new IOException("wrong B/H progression");rows.add(v);}}catch(NumberFormatException damaged){throw new IOException("invalid B/H curve",damaged);}
  return new CorrectedCombatBaseCurve(rows,pin);
 }
 Value at(int level){return level>=1&&level<=10?rows.get(level-1):null;}
}
