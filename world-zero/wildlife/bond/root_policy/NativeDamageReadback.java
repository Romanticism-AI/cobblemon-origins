package origins.partybond.root;
/** Post-armor/pre-absorption operand conservation: both actual HP and stock absorption loss count. */
final class NativeDamageReadback {
    private NativeDamageReadback(){}
    static boolean bounded(float hp,float absorption,float afterHp,float afterAbsorption,float operand){
        if(!Float.isFinite(hp)||!Float.isFinite(absorption)||!Float.isFinite(afterHp)||!Float.isFinite(afterAbsorption)||!Float.isFinite(operand)
            ||hp<=0||absorption<0||afterHp<0||afterHp>hp||afterAbsorption<0||afterAbsorption>absorption||operand<0)return false;
        return (double)hp-afterHp+(double)absorption-afterAbsorption<=(double)operand+Math.ulp(hp)+Math.ulp(absorption);
    }
}
