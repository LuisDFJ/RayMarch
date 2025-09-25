import math
import struct
import zlib
from typing import Callable, Self
import random

TOL = 1E-10

class PNG:
    SIGNATURE = b"\x89\x50\x4E\x47\x0D\x0A\x1A\x0A"
    def chunk( chunk : str , data : bytes ):
        payload = chunk.encode( "ascii" ) + data
        return struct.pack( ">I", len(data) ) + \
               payload + \
               struct.pack( ">I", zlib.crc32( payload ) & 0xFFFFFFFF )

    def IHDR( width : int, height : int ):
        return PNG.chunk( "IHDR", struct.pack(
            ">IIBBBBB",
            width,
            height,
            8,      # Bit depth
            6,      # Color type
            0,      # Compression
            0,      # Filter
            0,      # Interlace
        ) )
    
    def IDAT( width : int, height : int, data : bytes ):
        array = bytearray()
        for row in range( height ):
            array.append( 0 )
            off_1 = 4 * row * width
            off_2 = off_1 + 4 * width
            array.extend( data[ off_1 : off_2 ] )
        return PNG.chunk( "IDAT", zlib.compress( bytes( array ) ) )

    def IEND():
        return PNG.chunk( "IEND", b"" )
    
    def encode( width : int, height : int, data : bytes ):
        return PNG.SIGNATURE +\
               PNG.IHDR( width, height ) +\
               PNG.IDAT( width, height, data ) +\
               PNG.IEND()

    def write( filename : str, width : int, height : int, data : bytes ):
        with open( filename, "wb" ) as pFile:
            pFile.write( PNG.encode( width, height, data) )


class Vec3:
    def __init__( A : Self, x : float = 0, y : float = 0, z : float = 0):
        A.x, A.y, A.z = x,y,z
    def __add__( A : Self, B : Self ):
        return Vec3( A.x+B.x, A.y+B.y, A.z+B.z )
    def __neg__( A : Self ):
        return Vec3( -A.x, -A.y, -A.z )
    def __sub__( A : Self, B : Self ):
        return A + (-B)
    def __mul__( A : Self, a : float ):
        return Vec3( a*A.x, a*A.y, a*A.z )
    def __rmul__( A : Self, a : float ):
        return A * a
    def __str__( A : Self ):
        return f"({A.x}, {A.y}, {A.z})"
    def __iter__( A : Self ):
        yield A.x
        yield A.y
        yield A.z
    def __truediv__( A : Self, a : float ):
        return A * ( 1 / ( a + TOL ) )
    def __invert__( A : Self ):
        return A / A.norm()
    def norm( A : Self ):
        return math.sqrt( A ** A )
    def norm2( A : Self ):
        return A ** A
    def cross( A : Self, B : Self ):
        return Vec3( A.y*B.z - A.z*B.y, A.z*B.x - A.x*B.z, A.x*B.y - A.y*B.x )
    def __pow__( A : Self, B : Self ):
        return A.x * B.x + A.y * B.y + A.z * B.z
    def __mod__( A : Self, B : Self ):
        return Vec3( A.x*B.x, A.y*B.y, A.z*B.z )
    
class Vec4:
    def __init__( A : Self, x : float = 0, y : float = 0, z : float = 0, w : float = 0):
        A.x, A.y, A.z, A.w = x,y,z,w
    def __add__( A : Self, B : Self ):
        return Vec4( A.x+B.x, A.y+B.y, A.z+B.z, A.w+B.w )
    def __neg__( A : Self ):
        return Vec4( -A.x, -A.y, -A.z, -A.w )
    def __sub__( A : Self, B : Self ):
        return A + (-B)
    def __mul__( A : Self, a : float ):
        return Vec4( a*A.x, a*A.y, a*A.z, a*A.w )
    def __rmul__( A : Self, a : float ):
        return A * a
    def __str__( A : Self ):
        return f"({A.x}, {A.y}, {A.z}, {A.w})"
    def __iter__( A : Self ):
        yield A.x
        yield A.y
        yield A.z
        yield A.w
    def __truediv__( A : Self, a : float ):
        return A * ( 1 / ( a + TOL ) )
    def __invert__( A : Self ):
        return A / A.norm()
    def norm( A : Self ):
        return math.sqrt( A ** A )
    def __pow__( A : Self, B : Self ):
        return A.x * B.x + A.y * B.y + A.z * B.z + A.w * B.w

from math import cos, sin, tan

COLOR_PALETTE = [
    (1/256)*Vec3(239, 228, 210),
    (1/256)*Vec3(37, 77, 112),
    (1/256)*Vec3(19, 29, 79),
    (1/256)*Vec3(149, 76, 46)
]

class LookAt:
    def __init__( R : Self, eye : Vec3 = Vec3(1,1,1), center : Vec3 = Vec3(1.5,0,0), up : Vec3 = Vec3(0,1,0)):
        f = ~(center - eye)
        U = f.cross( up )
        V = U.cross( f )
        W = -f

        R.row = ( Vec3( U.x, V.x, W.x ),
                  Vec3( U.y, V.y, W.y ),
                  Vec3( U.z, V.z, W.z ) )
        R.col = ( U,
                  V,
                  W )
        R.eye = eye
        
    def traspose( R : Self ):
        R.row, R.col = R.col, R.row
        return R

    def rotate( R : Self, v : Vec3 ):
        return Vec3(
            R.row[0] ** v,
            R.row[1] ** v,
            R.row[2] ** v,
        )


class Rotation:
    def __init__( R : Self, r : float = 0.0, p : float = 0.0, y : float = 0.0):
        xx = cos(y)*cos(p)
        xy = cos(y)*sin(p)*sin(r) - sin(y)*cos(r)
        xz = cos(y)*sin(p)*cos(r) + sin(y)*sin(r)

        yx = sin(y)*cos(p)
        yy = sin(y)*sin(p)*sin(r) + cos(y)*cos(r)
        yz = sin(y)*cos(p)*cos(r) - cos(y)*sin(r)

        zx = -sin(p)
        zy = cos(y)*sin(p)
        zz = cos(y)*cos(p)

        R.row = ( Vec3( xx, xy, xz ),
                  Vec3( yx, yy, yz ),
                  Vec3( zx, zy, zz ) )
        R.col = ( Vec3( xx, yx, zx ),
                  Vec3( xy, yy, zy ),
                  Vec3( xz, yz, zz ) )
        
    def traspose( R : Self ):
        R.row, R.col = R.col, R.row
        return R

    def rotate( R : Self, v : Vec3 ):
        return Vec3(
            R.row[0] ** v,
            R.row[1] ** v,
            R.row[2] ** v,
        )

class Perspective:
    def __init__( R : Self, fov : float = 45, near : float = 0.1, far : float = 100.0 ):
        S = tan( math.radians( fov ) )
        R.row = (
            Vec3( 1/S,   0,              0 ),
            Vec3(   0, 1/S,              0 ),
            Vec3(   0,   0, far/(far-near) )
        )
        R.T = Vec3( 0,0, -far*near/( far - near ) )
    
    def transform( R : Self, v : Vec3 ):
        return ( Vec3(
            R.row[0] ** v,
            R.row[1] ** v,
            R.row[2] ** v,
        ) + R.T ) #/ ( v.z )

class Camera:
    def __init__(self, T : Vec3 = Vec3() ):
        self.R = LookAt( T )
        self.T = T
        self.P = Perspective()
        self.pos = T
    def __call__(self, v : Vec3):
        return self.P.transform( self.R.rotate( v ) - self.T )
        #return self.R.rotate( v ) - self.T

class RayMarcher:
    MAX_ITER = 2*128
    DIST_TOL = 0.005
    DIST_MAX = 5

    def __init__(self, width : int, height : int, sdf : Callable[ [float, float, float], float ], camera : Camera = Camera(), color : int = 0 ):
        self.width = width
        self.height = height
        self.sdf = sdf
        self.camera = camera
        self.col = COLOR_PALETTE[color]
        self.o = Vec3(0.0,0.0,0.0)
    
    def __iter__( self ):
        scale = lambda i, h: 2.0 * i / h - 1.0
        for j in range( self.height ):
            for i in range( self.width ):
                u,v = scale(i,self.width), scale(j,self.height)
                yield self( ~Vec3( u,v,1.0 ) )

    def __call__( self, v : Vec3 ):
        distance = 0.0
        for _ in range( RayMarcher.MAX_ITER ):
            p = self.camera( self.o + distance * v )
            d = self.sdf( *p )
            if d < RayMarcher.DIST_TOL:
                return self.color( Vec4( *self.col, 1.0 ), p )
            elif distance > RayMarcher.DIST_MAX:
                break
            distance += d
        return Vec4( 0.0, 0.0, 0.0, 0.0 )
    
    def normal( self, v : Vec3 ):
        h = RayMarcher.DIST_TOL / 1000

        # Tetrahedron Method        
        return ~( \
            Vec3( 1,-1,-1 )*self.sdf( *(v + Vec3( 1,-1,-1 )*h) ) +\
            Vec3(-1,-1, 1 )*self.sdf( *(v + Vec3(-1,-1, 1 )*h) ) +\
            Vec3(-1, 1,-1 )*self.sdf( *(v + Vec3(-1, 1,-1 )*h) ) +\
            Vec3( 1, 1, 1 )*self.sdf( *(v + Vec3( 1, 1, 1 )*h) )
        )
        
        # Central Differences
        #gx = self.sdf( *(v + Vec3(h,0,0)) ) - self.sdf( *(v - Vec3(h,0,0)) )
        #gy = self.sdf( *(v + Vec3(0,h,0)) ) - self.sdf( *(v - Vec3(0,h,0)) )
        #gz = self.sdf( *(v + Vec3(0,0,h)) ) - self.sdf( *(v - Vec3(0,0,h)) )
        #return ~Vec3( gx,gy,gz )
    
    def color( self, c : Vec4, o : Vec3 ):

        #c = Vec4( *mix( COLOR_PALETTE[0], COLOR_PALETTE[3], sigmoid( *o ) ), 1 )

        cLight = Vec3( 1,1,1 )
        pLight = self.camera.pos

        L = ~(o - pLight)
        N = self.normal( o )
        V = ~(o - self.camera.T)
        H = ~(L + V)

        ambient = 0.1
        diffuse = max( N ** L, 0.0 )
        spec    = max( N ** H, 0.0 ) ** 128

        color = ( clamp( ambient + diffuse + spec, 1.0, 0.0 ) * cLight ) % Vec3( c.x,c.y,c.z )

        return Vec4( *color, c.w )


def smin( a, b, k : float = 0.005 ):
    h  = clamp( 0.5 + 0.5*(b-a)/k, 1.0, 0.0 )
    return mix( b,a, h ) - k*h*( 1.0 - h )

def smax( a, b, k : float = 0.005 ):
    h  = clamp( 0.5 - 0.5*(b-a)/k, 1.0, 0.0 )
    return mix( b,a, h ) + k*h*( 1.0 - h )

def strut( a : Vec3, b : Vec3, t : float ):
    def top( x,y,z ):
        p = Vec3(x,y,z)
        h = clamp( (p-a) ** (b-a) / ((b-a).norm()**2), 1,0 )
        return ( p-a - h*( b-a ) ).norm() - t
    return top

def bcc( t ):
    A = strut( Vec3( 1, 1,1), -Vec3( 1, 1,1), t )
    B = strut( Vec3( 1,-1,1), -Vec3( 1,-1,1), t )
    C = strut( Vec3(-1, 1,1), -Vec3(-1, 1,1), t )
    D = strut( Vec3(-1,-1,1), -Vec3(-1,-1,1), t )
    return union( A, union( B, union( C, D ) ) )

def bccP( t ):
    A = thicken( t, plane( Vec3( 1, 1, 0) ) )
    B = thicken( t, plane( Vec3(-1, 1, 0) ) )
    C = thicken( t, plane( Vec3( 1, 0, 1) ) )
    D = thicken( t, plane( Vec3(-1, 0, 1) ) )
    E = thicken( t, plane( Vec3( 0, 1, 1) ) )
    F = thicken( t, plane( Vec3( 0,-1, 1) ) )
    return union( A, union( B, union( C, union( D, union( E, F ) ) ) ) )

clamp   = lambda x, up, do: min( max( x, do ), up )
mix     = lambda x, y, k: (1 - k) * x + k*y
square  = lambda l: lambda x,y: max( max( -l - x, x - l ), max( -l - y, y - l ) )
rectan  = lambda l,w: lambda x,y: max( max( -l - x, x - l ), max( -w - y, y - w ) )
circle  = lambda r: lambda x,y: math.sqrt( x**2 + y**2 ) - r
extrude = lambda l, top : lambda x,y,z: max( top(x,y), max( -l -z, z - l ) )

cube    = lambda l:     extrude(l,square(l))
box     = lambda l,w,d: extrude(d,rectan(l,w))
cyl     = lambda l,r:   extrude( l, circle(r) )

length = lambda x,y,z : math.sqrt( x**2 + y**2 + z**2 )

sphere = lambda c, r : lambda x,y,z : length( x - c.x ,y - c.y,z - c.z ) - r
tsum   = lambda topA, topB: lambda x,y,z: topA(x,y,z) + topB(x,y,z) 
distortion = lambda x,y,z: 0.15 * math.sin( 5*x ) * math.sin( 5*y ) * math.sin( 5*z )

intersection = lambda topA, topB: lambda x,y,z: smax( topA(x,y,z), topB(x,y,z) )
union = lambda topA, topB: lambda x,y,z: min( topA(x,y,z), topB(x,y,z) )

plane  = lambda n, o = 0: lambda x,y,z: Vec3(x,y,z)**(~n) - o

gyroid = lambda x,y,z: math.sin( x ) * math.cos( y ) + math.sin( y ) * math.cos( z ) + math.sin( z ) * math.cos( x )
diamon = lambda x,y,z: math.sin( x ) * math.sin( y ) * math.sin( z ) + math.cos( x ) * math.cos( y ) * math.cos( z )

scale = lambda s, top: lambda x,y,z: top( s*x,s*y,s*z ) / s
scale_g  = lambda s, top: lambda x,y,z: top( s(x,y,z)*x,s(x,y,z)*y,s(x,y,z)*z ) / s(x,y,z)
thicken  = lambda t, top: lambda x,y,z: abs( top(x,y,z) ) - t
thicken_s= lambda t, top: lambda x,y,z: top(x,y,z)**2 - t**2
thicken_g= lambda t, top: lambda x,y,z: top(x,y,z) ** 2 - t(x,y,z)**2
offset = lambda o, topA: lambda x,y,z: topA( x,y,z ) - o

repeat = lambda s, topA: lambda x,y,z: topA( x-s*round(x/s),y-s*round(y/s),z-s*round(z/s) )

from math import exp
k = 14
sigmoid = lambda x,y,z: 1./(1. + exp(-k*(x)))

def scale_distortion( w : float, o : float, topA, N : int = 3 ):
    from random import random
    top = scale( w, offset( o, topA ) )
    for i in range( 1, N ):
        top = tsum( top, scale( 0.5 * random() + 2**i*w, offset( o + 0.2**i , topA ) ) )
    return top

def honeycomb( t : float ):
    A = thicken( t, plane( Vec3( 1, 1, 0) ) )
    B = thicken( t, plane( Vec3(-1, 1, 0) ) )
    return union( A, B )

def hybrid( topA, topB ):
    return lambda x,y,z: mix( topA(x,y,z), topB(x,y,z), sigmoid(x,y,z) )



#SDF = intersection( thicken_s( 0.05, scale( math.pi, gyroid ) ), cube(1) )

#SDF = intersection( bcc( 0.2 ), cube(1) )

#SDF = intersection( bccP( 0.05 ), cube(1) )

#SDF  = intersection( honeycomb( 0.1 ), cube( 1 ) )

#SDF = intersection( thicken_g( lambda x,y,z: 0.1 * (x + 3)/2 , scale( math.pi, gyroid ) ), box(2,1,1) )
#SDF = intersection( thicken( 0.05 , scale_g( lambda x,y,z: math.pi * (x/4 - 3)/2, gyroid ) ), box(2,1,1) )
#SDF = intersection( thicken( 0.05 , scale( math.pi, gyroid ) ), box(2,1,1) )
#SDF = intersection( scale( 2*math.pi, offset( -0.9, gyroid ) ), box(2,1,1) )
#SDF = intersection( scale_distortion( 2*math.pi, -0.6, gyroid ), cube(1) )
#SDF = box( 2, 1, 1 )

BCC = repeat( 0.5, scale( 0.5, bcc(0.03) ) )
GYR = thicken_s( 0.1, scale( math.pi, gyroid ) )
DIA = thicken_s( 0.03, scale( math.pi, diamon ) )

#SDF = intersection( hybrid( GYR, DIA ), box(3,1.5,1) )

SDF = intersection( BCC, box(3,1,1) )

for i,col in enumerate( ["white","blue","dark_blue","orange"] ):
    S = 6
    width, height = int( 1024/S ),int( 1024/S )
    # 1.8*Vec3(0.75,0.75,1)
    RM = RayMarcher( width, height, SDF, Camera( Vec3(3.5,-0.5,2) ), i )
    array = bytearray()
    for color in RM:
        array.extend( [ int( c * 255 ) for c in color ] )
    print( f"Render: {col} ready!" )
    PNG.write( f"render_{col}.png", width, height, array )
    break
    
