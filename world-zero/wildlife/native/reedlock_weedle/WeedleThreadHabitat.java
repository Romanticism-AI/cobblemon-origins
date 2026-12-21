package origins.reedlock.weedle;
import java.util.List;

/** Exact composed southern floodgate bank. This is geometry, not admission. */
final class WeedleThreadHabitat {
    static final String ARCHIVE="24c9561a652ecb610b38a2ce44e987c012339c8c3be87c5d65126dc2c80b41f9";
    static final String COMMERCIAL_ARCHIVE="31dbad4ed5bfd9f01ccc409dd5007daa5de333a2185319f3c26e9dcf1cbd63f9";
    static final String CURRENT_ARCHIVE="02c5871b97f3ed2107f1b5fc9e4115e2f94f210614da975a702d91e8277920b7";
    static final String FINAL_ARCHIVE="860dad885aa3fc86202c126d61e4428b0e809362099a6ca259ee3e3daa539a06";
    static final String REGION="082ae1fcbe0f454246b30db468a618bb95c9d3bc98c13364553a2e870e59b8cf";
    record Tread(int x,int y,int z,String floor){}
    record Cell(int x,int y,int z){}
    static final List<Tread> TREADS=List.of(
        new Tread(1241,64,474,"minecraft:polished_tuff"),
        new Tread(1242,64,474,"minecraft:tuff"),
        new Tread(1243,63,474,"minecraft:tuff"),
        new Tread(1244,63,474,"minecraft:tuff"),
        new Tread(1245,63,474,"minecraft:moss_block"),
        new Tread(1246,63,474,"minecraft:moss_block"),
        new Tread(1247,63,474,"minecraft:moss_block"),
        new Tread(1247,63,475,"minecraft:moss_block"),
        new Tread(1247,63,476,"minecraft:moss_block"),
        new Tread(1247,63,477,"minecraft:tuff"),
        new Tread(1247,63,478,"minecraft:tuff"),
        new Tread(1246,63,477,"minecraft:tuff"),
        new Tread(1246,63,478,"minecraft:tuff"),
        new Tread(1246,63,479,"minecraft:tuff"),
        new Tread(1247,63,479,"minecraft:tuff"),
        new Tread(1248,63,477,"minecraft:tuff"),
        new Tread(1248,63,478,"minecraft:tuff"),
        new Tread(1248,63,479,"minecraft:tuff"));
    static final List<Cell> RAYS=List.of(
        new Cell(1241,65,474),
        new Cell(1242,65,474),
        new Cell(1242,65,475),
        new Cell(1243,65,475),
        new Cell(1243,64,475),
        new Cell(1243,64,476),
        new Cell(1244,64,476),
        new Cell(1245,64,476),
        new Cell(1245,64,477),
        new Cell(1245,63,477),
        new Cell(1246,63,477),
        new Cell(1246,63,478),
        new Cell(1247,63,478),
        new Cell(1247,64,475),
        new Cell(1247,64,476),
        new Cell(1247,64,477),
        new Cell(1247,63,477),
        new Cell(1247,64,478));
    private WeedleThreadHabitat(){}
    static boolean pins(String archive,String region){return ARCHIVE.equals(archive)&&REGION.equals(region);}
    static boolean commercialPins(String archive,String region){return COMMERCIAL_ARCHIVE.equals(archive)&&REGION.equals(region);}
    static boolean currentPins(String archive,String region){return CURRENT_ARCHIVE.equals(archive)&&REGION.equals(region);}
    static boolean finalPins(String archive,String region){return FINAL_ARCHIVE.equals(archive)&&REGION.equals(region);}
    static boolean standing(double x,double y,double z,int a,int b,int c){
        return Math.abs(x-a-.5)<=.46&&Math.abs(y-b)<=.12&&Math.abs(z-c-.5)<=.46;
    }
    static boolean bed(double x,double y,double z){return standing(x,y,z,1247,63,478);}
    static WeedleThreadWindow.Zone zone(double x,double y,double z){
        // Broad enough for a continuous cardinal crossing, but never the bed itself.
        if(!Double.isFinite(x)||!Double.isFinite(y)||!Double.isFinite(z)
            ||Math.abs(x-1247.5)>.46||Math.abs(y-63)>.12)return WeedleThreadWindow.Zone.OUTSIDE;
        if(z>=475&&z<476)return WeedleThreadWindow.Zone.FRINGE;
        if(z>=476&&z<478)return WeedleThreadWindow.Zone.INNER;
        return WeedleThreadWindow.Zone.OUTSIDE;
    }
    static boolean near(double x,double y,double z){return Math.abs(x-1247.5)<=8&&Math.abs(y-63)<=5&&Math.abs(z-478.5)<=8;}
}
