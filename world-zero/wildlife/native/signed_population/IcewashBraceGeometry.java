package origins.population.signed;

/** Finite body and short direct-hit boundary, without any native effects or authority. */
final class IcewashBraceGeometry {
    private IcewashBraceGeometry(){}
    static boolean body(double x0,double y0,double z0,double x1,double y1,double z1){
        if(!finite(x0,y0,z0,x1,y1,z1))return false;
        double width=x1-x0,depth=z1-z0,height=y1-y0;
        return width>0&&depth>0&&height>0&&width<=.951&&depth<=.951&&height<=.801
            &&x0>=-1871&&x1<=-1868&&z0>=-1827&&z1<=-1824&&y0>=115.94&&y0<=116.12&&y1<=117
            &&Math.abs((x0+x1)/2+1869.5)<=.3&&Math.abs((z0+z1)/2+1825.5)<=.3;
    }
    static boolean contact(double px,double py,double pz,double x,double y,double z){
        if(!finite(px,py,pz,x,y,z)||px< -1873||px>=-1865.5||pz< -1829||pz>=-1822||py<115||py>=118)
            return false;
        double dx=px-x,dy=py-y,dz=pz-z;
        return dx*dx+dy*dy+dz*dz<=16;
    }
    static boolean dry(String floor){
        return switch(floor){
            case "minecraft:packed_ice","minecraft:cobblestone","minecraft:andesite","minecraft:calcite","minecraft:stone",
                 "minecraft:snow_block","minecraft:tuff" -> true;
            default -> false;
        };
    }
    private static boolean finite(double... readings){
        for(double n:readings)if(!Double.isFinite(n))return false;
        return true;
    }
}
