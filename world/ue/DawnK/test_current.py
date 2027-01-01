"""Run from a source checkout with libshaderc, without Unreal or private art."""
import ast
import ctypes as c
from ctypes.util import find_library
from pathlib import Path
import math
import unittest

from water_units import water_units, grass_units
from wake_k import upgrade

HERE = Path(__file__).resolve().parent
J = HERE.parent / 'DawnJ'


def compile_hlsl(units):
    lib = c.CDLL(find_library('shaderc') or 'libshaderc.so.1')
    ptr, string, size = c.c_void_p, c.c_char_p, c.c_size_t

    def api(name, result, *args):
        f = getattr(lib, 'shaderc_' + name)
        f.argtypes, f.restype = args, result
        return f

    compiler = api('compiler_initialize', ptr)()
    options = api('compile_options_initialize', ptr)()
    try:
        api('compile_options_set_source_language', None, ptr, c.c_int)(options, 1)
        compile_unit = api('compile_into_spv', ptr, ptr, string, size, c.c_int, string, string, ptr)
        for name, stage, source in units:
            code = source.encode()
            result = compile_unit(compiler, code, len(code), stage, name.encode(), b'main', options)
            try:
                if api('result_get_compilation_status', c.c_int, ptr)(result):
                    raise RuntimeError(api('result_get_error_message', string, ptr)(result).decode())
                print(name, api('result_get_length', size, ptr)(result), 'SPIR-V bytes')
            finally:
                api('result_release', None, ptr)(result)
    finally:
        api('compile_options_release', None, ptr)(options)
        api('compiler_release', None, ptr)(compiler)


class Current(unittest.TestCase):
    def test_materials(self):
        units = water_units(HERE, J/'Wave.usf')
        stone = next(ast.literal_eval(x.value) for x in ast.parse((HERE/'garden_k.py').read_text()).body
                     if isinstance(x, ast.Assign) and x.targets[0].id == 'STONE')
        units.append(('StoneK', 1, 'float3 main(float4 q:TEXCOORD0):SV_TARGET {'
                      'float3 Ground=q.xyz;float Bank=q.w,Seed=q.x;' + stone + '}'))
        compile_hlsl(units + grass_units(HERE))

    def test_turf(self):
        import numpy as np
        import struct
        from turf import bake
        inner = dict(v=np.array([[0,0,0],[1,0,0],[0,1,0]]), t=np.array([[0,1,2]]), c=np.eye(3))
        wide = dict(v=np.array([[1,1,1],[5,1,1],[1,5,1]]), t=inner["t"],
                    c=np.array([[.2,.6,.4],[.4,.4,.4],[0,.8,.4]]))
        roots = np.array([[.25,.25,0],[2,2,1],[.25,.25,0],[0,0,0]])
        raw = bake(inner, wide, roots)
        self.assertEqual(raw, bake(inner, wide, roots[::-1]))
        out = {(x,y):np.array([int(np.float32(code))//k%128 for k in (16384,128,1)])/127
               for x,y,code in struct.iter_unpack('<iiI', raw)}
        self.assertEqual(len(out), 3)
        np.testing.assert_allclose(out[250,250], [.5,.25,.25], atol=.004)
        np.testing.assert_allclose(out[2000,2000], [.2,.6,.4], atol=.004)
        np.testing.assert_allclose(out[0,0], [1,0,0])

    def test_receiver(self):
        source = (J/'DawnWake.cpp').read_text()
        result = upgrade(source)
        self.assertEqual(result, upgrade(result))
        self.assertLess(result.index('Seat++'), result.index('Foot<'))
        self.assertIn('if(Life<=0){InWater=MoveTemp(Wet);return;}', result)
        self.assertIn('if(Input.A.Z>0 || Input.B.Z>0 || Input.Boat.Z>0)', result)
        with self.assertRaises(ValueError):
            upgrade(source.replace('Seat++', '++Seat'))

    def test_wrap(self):
        def sample(clock, flow):
            t = clock * .25 % 1
            u = abs(t - .5) * 2
            weight = u*u*(3-2*u)
            def tex(phase):
                return math.sin(math.tau * (.17 - flow*.24*phase))
            return (1-weight)*tex(t) + weight*tex((t+.5) % 1)
        for flow in (-1., -.39, .01, .72, 1.):
            for at in range(0, 66, 2):
                self.assertAlmostEqual(sample((at-1e-7)%64, flow), sample((at+1e-7)%64, flow), places=6)
            for at in range(240):
                self.assertAlmostEqual(sample(at/60, flow), sample(3600+at/60, flow), places=10)


if __name__ == '__main__':
    unittest.main()
