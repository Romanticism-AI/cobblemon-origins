package origins.partybond.root;
import java.util.*;
import javax.crypto.spec.SecretKeySpec;
public final class CorrectedBondDeckTest {
 private static int checks;private static void ok(boolean b){checks++;if(!b)throw new AssertionError("check "+checks);}
 private static void vector(CorrectedBondDeck deck,UUID owner,String expected,int... caps){
  ok(deck.perfect(owner).equals(expected));String[] families={"F001","F013","F041","F061","F069","F090"};
  for(int i=0;i<families.length;i++)ok(deck.cap(owner,families[i])==caps[i]);
 }
 public static void main(String[] args){
  byte[] bytes=new byte[32];for(int i=0;i<bytes.length;i++)bytes[i]=(byte)i;
  var key=new SecretKeySpec(bytes,"HmacSHA256");var one=UUID.fromString("00000000-0000-0001-0000-000000000001");var two=UUID.fromString("123e4567-e89b-12d3-a456-426614174000");
  // Cross-language vectors from the exact historical Python affinity_deck.py.
  vector(new CorrectedBondDeck(key,1),one,"F068",41,30,18,36,61,18);
  vector(new CorrectedBondDeck(key,1),two,"F054",59,79,45,46,8,50);
  vector(new CorrectedBondDeck(key,55),one,"F068",59,66,99,63,79,72);
  vector(new CorrectedBondDeck(key,55),two,"F054",95,97,81,55,98,77);
  vector(new CorrectedBondDeck(key,99),one,"F068",99,99,99,99,99,99);
  vector(new CorrectedBondDeck(key,99),two,"F054",99,99,99,99,99,99);
  int count=0;var specimen=UUID.randomUUID();var deck=new CorrectedBondDeck(key,55);var reopened=new CorrectedBondDeck(key,55);
  for(int n=1;n<=90;n++){String f=String.format(Locale.ROOT,"F%03d",n);int cap=deck.cap(one,f);ok(cap>=55&&cap<=100&&cap==reopened.cap(one,f));if(cap==100)count++;ok(deck.typeIndex(one,f,specimen,1)==0);int choice=deck.typeIndex(one,f,specimen,2);ok(choice>=0&&choice<=1&&reopened.typeIndex(one,f,specimen,2)==choice);}
  ok(count==1);
  var session=new Object();var life=new Object();
  ok(CorrectedNativeBondSelection.sameCharacter(session,life,6,session,life,6));
  ok(!CorrectedNativeBondSelection.sameCharacter(session,life,6,new Object(),life,6));
  ok(!CorrectedNativeBondSelection.sameCharacter(session,life,6,session,new Object(),6));
  ok(!CorrectedNativeBondSelection.sameCharacter(session,life,6,session,life,1));
  ok(!CorrectedNativeBondSelection.sameCharacter(null,life,6,null,life,6));
  for(var f:List.of("", "F1","F000","F091"))try{deck.cap(one,f);throw new AssertionError();}catch(IllegalArgumentException expected){checks++;}
  try{deck.cap(one,null);throw new AssertionError();}catch(IllegalArgumentException expected){checks++;}
  try{deck.cap(new UUID(0,0),"F001");throw new AssertionError();}catch(IllegalArgumentException expected){checks++;}
  try{new CorrectedBondDeck(new SecretKeySpec(new byte[32],"HmacSHA256"),55);throw new AssertionError();}catch(IllegalArgumentException expected){checks++;}
  try{new CorrectedBondDeck(key,100);throw new AssertionError();}catch(IllegalArgumentException expected){checks++;}
  System.out.println("PASS corrected exact Bond cap deck Python parity and stable native type selection checks="+checks+"; session lease OFF, no key shipped");
 }
}
