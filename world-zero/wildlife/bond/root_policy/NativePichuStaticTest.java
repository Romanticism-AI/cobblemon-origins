package origins.partybond.root;
import static origins.partybond.root.NativePichuStatic.*;
import static origins.partybond.root.PidgeyKeenEye.V;
final class NativePichuStaticTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Skill.SPARK).state()==State.OFF&&!off.advance(1));
        ok(Skill.SPARK.cast==4&&Skill.SPARK.cd==80&&Skill.NUZZLE.cast==3&&Skill.NUZZLE.cd==120&&Skill.SHORTOUT.cast==8&&Skill.SHORTOUT.cd==260);
        ok(percent(Skill.SPARK,0)==102&&percent(Skill.NUZZLE,0)==83&&percent(Skill.SHORTOUT,0)==105&&percent(Skill.SHORTOUT,1)==127&&percent(Skill.SHORTOUT,2)==149&&percent(Skill.SHORTOUT,3)==0);
        ok(slow(Kind.NORMAL)==24&&duration(Kind.NORMAL)==40&&slow(Kind.ELITE)==12&&duration(Kind.ELITE)==20&&slow(Kind.BOSS)==0);
        var a=new V(0,1,0);ok(cone(a,new V(8,1,0),1,0)&&!cone(a,new V(8.01,1,0),1,0)&&cone(a,new V(5,1,3),1,0)&&!cone(a,new V(5,1,3.3),1,0));
        System.out.println("PASS F050 native closed 102 Spark,83 Nuzzle,105/127/149 Shortout, no third, 65-degree 8-block, exact native 24/12 control");
    }
}
