"""Shared studio lighting, used by the full render and the phone light map."""
LIGHTS = dict(
    ambient=0.08,
    areas=dict(
        Key=dict(loc=(-2.8, -4.6, 6.0), size=(4.0, 4.0), power=1000, color=(0.97, 0.985, 1.02)),
        Fill=dict(loc=(-4.5, -5.5, -1.8), size=(4, 4), power=95, color=(1, 0.95, 0.87)),
        RimR=dict(loc=(4.2, 3.2, -0.6), size=(1.2, 5), power=230, color=(1, 0.99, 0.97)),
        RimL=dict(loc=(-4.2, 3.4, -0.4), size=(1.2, 5), power=130, color=(1, 0.99, 0.97)),
        RimB=dict(loc=(0.8, 3.4, -4.2), size=(5, 1.2), power=170, color=(1, 0.99, 0.97)),
        RimT=dict(loc=(0, 3.6, 4.2), size=(4, 1.2), power=130, color=(1, 0.99, 0.97)),
    ),
    panes=dict(  # window shapes traced from the visor reflections
        PaneA=([(-0.561, 0.323), (-0.353, 0.216), (-0.226, 0.472), (-0.328, 0.524), (-0.478, 0.425)], 6.5),
        PaneB=([(-0.254, 0.500), (-0.188, 0.450), (0.278, 0.420), (0.353, 0.509), (0.147, 0.588), (-0.114, 0.580)], 1.0),
        PaneD=([(0.410, 0.455), (0.520, 0.400), (0.660, 0.560), (0.440, 0.680)], 2.2),
        PaneC=([('az', 127, -50), ('az', 160, -50), ('az', 160, 55), ('az', 127, 55)], 2.6),
    ),
)
