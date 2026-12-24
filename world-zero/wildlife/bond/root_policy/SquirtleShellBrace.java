package origins.partybond.root;

/** F026 Stage II 0.22 reviewed candidate, not a mounted spell.
 * One ordinary frontal hit within exactly one second, no equipment
 * prerequisite, no invulnerability or area protection. The blocked portion
 * is a distinct operand from actually lost HP/absorption; Torrent may only
 * evaluate it after independent exact native normal-return evidence. */
final class SquirtleShellBrace {
    static final int PERCENT=35,DURATION=20,COOLDOWN=200,CAST=0;
    static final double HALF_ANGLE=55.0;
    private static final double MIN_COS=Math.cos(Math.toRadians(HALF_ANGLE));
    private SquirtleShellBrace(){}
    static boolean active(long cast,long now){
        return cast>=0&&cast<=Long.MAX_VALUE-DURATION&&now>=cast&&now<cast+DURATION;
    }
    static boolean frontal(float yaw,double dx,double dz){
        if(!Float.isFinite(yaw)||!Double.isFinite(dx)||!Double.isFinite(dz))return false;
        double norm=Math.hypot(dx,dz),rad=Math.toRadians(yaw);
        if(!Double.isFinite(norm)||norm<=1e-8)return false;
        // Native yaw 0 faces +Z. Test the actual horizontal centre-to-centre
        // ray; vertical overlap by itself can never satisfy this geometry.
        return (-Math.sin(rad)*dx+Math.cos(rad)*dz)/norm>=MIN_COS-1e-9;
    }
    static float operand(float stock,int strongestEligiblePercent,boolean direct,boolean frontal,boolean scripted){
        if(!Float.isFinite(stock)||stock<=0||strongestEligiblePercent<0||strongestEligiblePercent>100||
           strongestEligiblePercent>=PERCENT||!direct||!frontal||scripted)return stock;
        double exact=(double)stock*(100-PERCENT)/100.0;
        float rounded=(float)exact;
        return rounded<exact?Math.nextUp(rounded):rounded;
    }
    /** Actual float precision: never infer a 5% block from HP difference or
     * round a barely insufficient block up into Torrent's requirement.
     * Detached policy helper, call only on original positive native debit
     * with exact pre/post readback and unambiguous normal return. */
    static boolean qualifiesTorrent(float stock,float replacement,float maxHp,float beforeHp,float beforeAbs,
                                     float afterHp,float afterAbs,boolean exactNormalReturn){
        if(!exactNormalReturn||!Float.isFinite(maxHp)||maxHp<=0||!Float.isFinite(beforeHp)||beforeHp<=0||beforeHp>maxHp||
           !Float.isFinite(afterHp)||afterHp<=0||afterHp>beforeHp||!Float.isFinite(beforeAbs)||beforeAbs<0||
           !Float.isFinite(afterAbs)||afterAbs<0||afterAbs>beforeAbs||
           !Float.isFinite(stock)||stock<=0||!Float.isFinite(replacement)||replacement<=0||replacement>=stock||
           replacement!=operand(stock,0,true,true,false))return false;
        double settledLoss=(double)beforeHp-afterHp+(double)beforeAbs-afterAbs;
        double tolerance=(double)Math.ulp(beforeHp)+Math.ulp(beforeAbs)+Math.ulp(replacement);
        if(settledLoss<=0||Math.abs(settledLoss-replacement)>tolerance)return false;
        return ((double)stock-replacement)*20.0>=maxHp;
    }
}
