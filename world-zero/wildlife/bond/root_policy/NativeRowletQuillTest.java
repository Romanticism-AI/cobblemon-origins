package origins.partybond.root;
import static origins.partybond.root.NativeRowletQuill.*;
import static origins.partybond.root.PidgeyKeenEye.*;
final class NativeRowletQuillTest{
    static void ok(boolean x){if(!x)throw new AssertionError();}
    public static void main(String[] args)throws Exception{
        var off=candidateOnly(false,null,null,null,null,null,null,null,null,null);
        ok(off.cast(new Object(),1,Step.AIM,Skill.STAKE).state()==State.OFF&&!off.advance(1));
        ok(Skill.STAKE.cast==6&&Skill.STAKE.cd==140&&Skill.STAKE.range==12&&Skill.DART.cast==5&&Skill.DART.cd==80&&Skill.FAN.cast==7&&Skill.FAN.cd==160&&Skill.RETURN.cast==9&&Skill.RETURN.cd==280);
        ok(percent(Skill.DART,false)==112&&percent(Skill.FAN,true)==95&&percent(Skill.RETURN,false)==95&&percent(Skill.RETURN,true)==135&&Skill.DART.element==Element.GRASS&&Skill.RETURN.element==Element.FLYING);
        var eye=new V(0,1,0);ok(cone(eye,new V(8,1,0),1,0)&&!cone(eye,new V(8.001,1,0),1,0)&&cone(eye,new V(3,1,1.35),1,0)&&!cone(eye,new V(3,1,1.45),1,0));
        var stake=new V(8,1,0);ok(path(eye,stake,new V(8,1,7))&&!path(eye,stake,new V(8,1,7.001))&&!path(eye,stake,stake)&&!path(eye,eye,stake));
        var receipt=new Object();var body=new Object();ok(duplicateAllowed(receipt,receipt,body,body,Kind.NORMAL,Kind.NORMAL)&&!duplicateAllowed(receipt,new Object(),body,body,Kind.NORMAL,Kind.NORMAL)&&!duplicateAllowed(receipt,receipt,body,new Object(),Kind.NORMAL,Kind.NORMAL)&&!duplicateAllowed(receipt,receipt,body,body,Kind.NORMAL,Kind.ELITE)&&!duplicateAllowed(null,null,null,null,null,null));
        System.out.println("PASS F053 native closed unique 160t stake, 112 Leaf Dart,95 Fan/50deg/8,135/95 Return Quill max15 two-leg geometry and exact dual-ID dedup; no unproved Overgrow/Silent Roost");
    }
}
