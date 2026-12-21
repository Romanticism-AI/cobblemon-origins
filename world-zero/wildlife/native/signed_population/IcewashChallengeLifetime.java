package origins.population.signed;

/** Pure temporal policy only, not a real challenge or terminal proof. */
final class IcewashChallengeLifetime {
    private IcewashChallengeLifetime(){}
    static boolean mayWait(int now,int expires,boolean spent,int witnessedTick,boolean exactNativeWindow){
        if(now<0||expires<=now||!exactNativeWindow)return false;
        if(!spent)return witnessedTick==-1;
        return witnessedTick>=0&&now>=witnessedTick&&now-(long)witnessedTick<=1;
    }
}
