package origins.partybond.root;

/** Exact canonical F025 one-hit directional mitigation, independent from
 * repeated Guardian stances and all damage, threat, party, or movement skills.
 * Pure damage operand policy only: no native writer or cast authority. */
final class SphealBreakwaterBrace {
 static final int PERCENT=30,DURATION=26,COOLDOWN=320,CAST=0;
 static float operand(float stock,int stronger,boolean direct,boolean frontal,boolean script){
  if(!Float.isFinite(stock)||stock<=0||stronger<0||stronger>100||stronger>=PERCENT||!direct||!frontal||script)return stock;
  double exact=(double)stock*(100-PERCENT)/100.0;float rounded=(float)exact;
  return rounded<exact?Math.nextUp(rounded):rounded;
 }
 static boolean active(long cast,long now){return cast>=0&&cast<=Long.MAX_VALUE-DURATION&&now>=cast&&now<cast+DURATION;}
 private SphealBreakwaterBrace(){}
}
