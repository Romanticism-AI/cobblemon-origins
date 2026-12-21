package origins.qa.lifecycle;
final class CurrentCombatCallbackFenceTest{
    private static void ok(boolean b){if(!b)throw new AssertionError();}
    public static void main(String[] ignored){
        var f=new CurrentCombatCallbackFence();Object s=new Object(),h=new Object(),ch=new Object(),p=new Object();
        var a=f.enter(true,s,h,ch,p,10);ok(a!=null&&f.matches(true,s,h,ch,a.witness(),10));
        ok(!f.matches(false,s,h,ch,a.witness(),10)&&!f.matches(true,s,h,new Object(),a.witness(),10)
            &&!f.matches(true,s,new Object(),ch,a.witness(),10)&&!f.matches(true,new Object(),h,ch,a.witness(),10)
            &&!f.matches(true,s,h,ch,new Object(),10)&&!f.matches(true,s,h,ch,a.witness(),11));
        ok(f.finish(a)&&!f.matches(true,s,h,ch,a.witness(),10));
        var leave=f.enter(false,s,h,ch,null,14);ok(leave!=null&&f.matches(false,s,h,ch,leave.witness(),14)&&!f.matches(false,s,h,ch,a.witness(),14));
        ok(f.finish(leave)&&!f.matches(false,s,h,ch,leave.witness(),14));
        var nested=f.enter(true,s,h,ch,p,20);ok(nested!=null&&f.enter(true,s,h,ch,p,20)==null
            &&!f.matches(true,s,h,ch,nested.witness(),20)&&!f.finish(nested)&&f.enter(true,s,h,ch,p,21)==null);
        System.out.println("PASS current lifecycle callback exact handler/channel/phase/tick witness, no post-return replay or nested reuse");
    }
}
