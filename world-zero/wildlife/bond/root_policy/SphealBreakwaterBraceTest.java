package origins.partybond.root;
final class SphealBreakwaterBraceTest{
 private static int checks;
 private static void ok(boolean v){if(!v)throw new AssertionError("F025 exact policy "+checks);checks++;}
 public static void main(String[] args){
  ok(SphealBreakwaterBrace.CAST==0&&SphealBreakwaterBrace.DURATION==26&&SphealBreakwaterBrace.COOLDOWN==320&&SphealBreakwaterBrace.PERCENT==30);
  ok(SphealBreakwaterBrace.operand(10,0,true,true,false)==7);ok(SphealBreakwaterBrace.operand(10,10,true,true,false)==7);
  ok(SphealBreakwaterBrace.operand(10,30,true,true,false)==10);ok(SphealBreakwaterBrace.operand(10,35,true,true,false)==10);
  ok(SphealBreakwaterBrace.operand(10,0,true,false,false)==10);ok(SphealBreakwaterBrace.operand(10,0,false,true,false)==10);
  ok(SphealBreakwaterBrace.operand(10,0,true,true,true)==10);ok(SphealBreakwaterBrace.operand(10,-1,true,true,false)==10);
  ok(SphealBreakwaterBrace.operand(10,101,true,true,false)==10);ok(Float.isNaN(SphealBreakwaterBrace.operand(Float.NaN,0,true,true,false)));
  ok(SphealBreakwaterBrace.operand(.1f,0,true,true,false)>=(double).1f*.7);
  long t=1L<<34;ok(SphealBreakwaterBrace.active(t,t));ok(SphealBreakwaterBrace.active(t,t+25));ok(!SphealBreakwaterBrace.active(t,t+26));ok(!SphealBreakwaterBrace.active(Long.MAX_VALUE,t));
  System.out.println("F025 exact one-hit mitigation operand checks="+checks+"; no native cast or guard writer");
 }
}
