package origins.nativeproof;

final class GuardianMultiSessionTest {
    private static int cases;
    private static void check(boolean expected,boolean value){if(expected!=value)throw new AssertionError("case "+cases);cases++;}
    public static void main(String[] args){
        Object p=new Object(),b=new Object(),other=new Object();
        var life=new GuardianMultiSession.Lifecycle();
        check(false,life.dispatch(p,10));check(false,life.start(p,b,10));check(false,life.end(b));
        check(true,life.prepare(p));check(false,life.prepare(p));check(false,life.dispatch(other,10));
        check(false,life.dispatch(p,-1));check(true,life.dispatch(p,10));check(false,life.dispatch(p,10));
        check(false,life.start(other,b,10));check(false,life.start(p,b,11));check(true,life.start(p,b,10));
        check(false,life.start(p,b,10));check(false,life.finish(b));check(false,life.end(other));check(true,life.end(b));
        check(false,life.end(b));check(false,life.finish(other));check(true,life.finish(b));check(false,life.finish(b));
        check(false,life.prepare(p));
        var denied=new GuardianMultiSession.Lifecycle();denied.prepare(p);denied.close();
        check(false,denied.dispatch(p,10));check(false,denied.prepare(p));
        System.out.println("PASS: "+cases+" exact single-dispatch symmetric session lifecycle/refusal cases");
    }
}
