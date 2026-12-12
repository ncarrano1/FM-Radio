"""Shaded PNG views of the enclosure with the radio inside (VTK, offscreen)."""
import os, sys
import vtk
import enclosure as e

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, 'renders'); os.makedirs(OUT, exist_ok=True)
SHELL, DOORC = (0.86, 0.85, 0.82), (0.62, 0.64, 0.68)
COL = {'pcb': (0.10, 0.42, 0.20), 'oled_pcb': (0.05, 0.2, 0.5), 'oled_frame': (0.05, 0.05, 0.06), 'speaker': (0.18, 0.18, 0.2),
       'holder': (0.08, 0.08, 0.09), 'sma': (0.85, 0.68, 0.25), 'jack_collar': (0.7, 0.7, 0.72), 'switch_lever': (0.05, 0.05, 0.05)}


def actor(w, color, shift=(0, 0, 0), opacity=1.0):
    pd = w.val().toVtkPolyData(0.05, 0.2)
    n = vtk.vtkPolyDataNormals(); n.SetInputData(pd); n.SetFeatureAngle(40); n.Update()
    m = vtk.vtkPolyDataMapper(); m.SetInputData(n.GetOutput()); m.ScalarVisibilityOff()
    a = vtk.vtkActor(); a.SetMapper(m); a.GetProperty().SetColor(*color); a.GetProperty().SetOpacity(opacity)
    a.GetProperty().SetSpecular(0.15); a.GetProperty().SetSpecularPower(20); a.SetPosition(*shift)
    return a


def shot(name, actors, direction, up=(0, 1, 0), zoom=1.0, size=(1600, 1100)):
    ren = vtk.vtkRenderer(); ren.SetBackground(1, 1, 1)
    for a in actors: ren.AddActor(a)
    win = vtk.vtkRenderWindow(); win.SetOffScreenRendering(1); win.AddRenderer(ren); win.SetSize(*size); win.SetMultiSamples(8)
    ren.ResetCamera(); cam = ren.GetActiveCamera(); fp = cam.GetFocalPoint(); d = cam.GetDistance()
    n = sum(c * c for c in direction) ** 0.5
    cam.SetPosition(*(fp[i] + direction[i] / n * d for i in range(3))); cam.SetViewUp(*up); cam.SetViewAngle(22)
    ren.ResetCamera(); cam.Zoom(zoom); ren.ResetCameraClippingRange()
    win.Render()
    w2i = vtk.vtkWindowToImageFilter(); w2i.SetInput(win); w2i.Update()
    wr = vtk.vtkPNGWriter(); wr.SetFileName(os.path.join(OUT, name)); wr.SetInputConnection(w2i.GetOutputPort()); wr.Write()
    print('wrote', name)


back, door, front = e.make_back(), e.make_door(), e.make_front()
K = e.keepouts(knob_bottom=9.0)


def radio(shift=(0, 0, 0)):
    acts = []
    for n, s in K.items():
        if s is None: continue
        c = COL.get(n, (0.05, 0.05, 0.05) if n.startswith('knob') else (0.75, 0.75, 0.78) if n.startswith(('shaft', 'm4', 'oled_post')) else (0.2, 0.2, 0.22))
        acts.append(actor(s, c, shift))
    return acts


shot('enclosure_front.png', [actor(front, SHELL), actor(back, SHELL), actor(door, DOORC)] + radio(), (0.55, -0.75, 1.0), zoom=1.25)
shot('enclosure_back.png', [actor(front, SHELL), actor(back, SHELL), actor(door, DOORC)] + radio(), (-0.6, -0.7, -1.0), zoom=1.25)
shot('enclosure_exploded.png', [actor(front, SHELL, (0, 0, 45)), actor(back, SHELL, (0, 0, -50)), actor(door, DOORC, (0, 0, -78))] + radio(), (0.9, -0.6, 0.55), zoom=1.2, size=(1600, 1300))
shot('front_cover_inside.png', [actor(front, SHELL)], (0.35, -0.6, -1.0), zoom=1.25)
shot('back_cover_inside.png', [actor(back, SHELL)], (0.35, -0.6, 1.0), zoom=1.25)
shot('back_cover_outside.png', [actor(back, SHELL), actor(door, DOORC, (0, 0, -14))], (-0.5, -0.6, -1.0), zoom=1.2)
