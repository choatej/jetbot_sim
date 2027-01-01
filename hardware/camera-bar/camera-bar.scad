// Wider stereo camera bar for the SparkFun JetBot camera mount. Units: mm.
//
// The bar bolts onto the existing front camera plate through the holes the
// cameras use now, and carries the cameras further apart.
//
// Printed with the camera (front) face on the bed: z = 0 is the front face and
// the spacer pad, which touches the existing plate, is on top. No supports.

part = "bar";        // "bar" or "fit_test"

old_baseline = 33.3; // measured lens spacing on the stock mount
new_baseline = 80;   // lens spacing on this bar

// Leopard Imaging LI-IMX219-MIPI-FF-NANO drawing: board 25 x 24,
// four 2 mm holes, 21 apart along the bar and 12.5 apart across it
hole_dx = 21;
hole_dy = 12.5;

spacer = 5;          // MEASURE: how far the bar stands off the existing plate
bar_t = 4;
bar_h = 20;
screw_d = 2.4;       // M2 clearance
nut_af = 4.3;        // M2 nut across flats, with print clearance
nut_depth = 1.8;
slot = 0.5;          // sideways play in the mounting holes, each way
$fn = 40;

bar_l = new_baseline + hole_dx + 5;
pad_l = old_baseline - hole_dx + 7;

// x positions of the two hole columns of the cameras at a given lens spacing
function columns(baseline) =
    [for (c = [-1, 1], h = [-1, 1]) c * baseline / 2 + h * hole_dx / 2];
inner = [-(old_baseline - hole_dx) / 2, (old_baseline - hole_dx) / 2];
rows = [-hole_dy / 2, hole_dy / 2];

module bar() {
    difference() {
        union() {
            translate([-bar_l / 2, -bar_h / 2, 0]) cube([bar_l, bar_h, bar_t]);
            translate([-pad_l / 2, -bar_h / 2, 0])
                cube([pad_l, bar_h, bar_t + spacer]);
        }
        // camera screws, with nut pockets in the back face
        for (x = columns(new_baseline), y = rows) translate([x, y, 0]) {
            translate([0, 0, -1]) cylinder(d = screw_d, h = bar_t + 2);
            translate([0, 0, bar_t - nut_depth])
                cylinder(d = nut_af / cos(30), h = nut_depth + 1, $fn = 6);
        }
        // screws into the existing plate
        for (x = inner, y = rows)
            hull() for (s = [-slot, slot]) translate([x + s, y, -1])
                cylinder(d = screw_d, h = bar_t + spacer + 2);
    }
}

// 1 mm template of the stock camera holes: lay it on the existing plate
module fit_test() {
    difference() {
        translate([-old_baseline / 2 - hole_dx / 2 - 3, -hole_dy / 2 - 3, 0])
            cube([old_baseline + hole_dx + 6, hole_dy + 6, 1]);
        for (x = columns(old_baseline), y = rows)
            translate([x, y, -1]) cylinder(d = screw_d, h = 3);
    }
}

// turned 45 degrees so the bar fits the 100 x 105 mm bed
if (part == "bar") rotate(45) bar(); else fit_test();
