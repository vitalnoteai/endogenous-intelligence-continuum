"""Public challenge expressions transcribed independently into the common DAG.

Sources and cost limits are in PROTOCOL.md. No training or scoring takes place here.
"""
import math


class Graph:
    def __init__(self):
        self.rows = []

    def __call__(self, op, *args):
        row = [op, *args]
        if row not in self.rows:
            self.rows.append(row)
        return self.rows.index(row)

    def const(self, value):
        return self('c', float(value))

    def horner(self, x, *coefficients):
        acc = self.const(coefficients[0])
        for coefficient in coefficients[1:]:
            acc = self('+', self('*', acc, x), self.const(coefficient))
        return acc

    def finish(self, op, *args):
        if self(op, *args) != len(self.rows) - 1:
            raise ValueError('output ordering')
        return {'nodes': self.rows}


def saga():
    # Asali et al., SAGA VI, A3. Reciprocate once for the series and n^-4.
    g = Graph()
    c = g.const
    n = g('x')
    a0, a1, a2, a3, a4, a5, a6 = (
        1.8073182821237496e-4, 3.7026973571904255e-5, -0.09149183119702775,
        2.6248718397705195, -0.9727511612512357, 94.78011643586419,
        -0.006044236674273689)
    u = g('/', c(1), n)
    u2 = g('*', u, u)
    asym = g('+', g('-', g('*', c(2), n), c(1 / 3)),
             g('*', u, g.horner(u, 46 / 25515, 4 / 405)))
    delta = g('-', c(a2), n)
    part1 = g('/', g('+', g('/', c(a0), g('+', n, g('exp', n))), c(a1)),
              g('*', delta, delta))
    shift = g('/', g.horner(n, a3, a4), g('+', g('*', u2, u2), c(a5)))
    part2 = g('/', g('+', g('log', n), shift), g('+', n, c(a6)))
    return g.finish('+', asym, g('*', part1, part2))


def lyon():
    # Lyon preprint 2611.14429v1, Sec. 9, Form B5, as printed.
    g = Graph()
    c = g.const
    a = g('*', c(2), g('x'))
    a1, a3, a4 = 0.285173, 0.180493, 0.196530
    b1, b2, b3 = 6.40642, 0.142651, 0.200966
    num = g('*', a, g('+', c(1/a1), g('*', g('*', a, a), g.horner(a, a4**-4, a3**-3))))
    den = g.horner(a, a4**-4, b3**-3, b2**-2, 1/b1, 1)
    weight = g('/', num, den)
    lo = math.exp(-0.577215664901532860606512090082402431)
    ln2 = math.log(2.0)
    top = g.horner(weight, ln2 - lo, lo)
    return g.finish('/', top, g('-', g('exp', g('/', c(ln2), a)), c(1)))


def kroger(order):
    # Kroeger, JNNFM 223 (2015), Eqs. 10 and 14.
    g = Graph()
    c = g.const
    x = g('x')
    z = g('*', x, x)
    pole = g('-', c(1), z)
    if order == 11:
        return g.finish('/', g('*', c(3), x), g('*', pole, g.horner(z, .5, 1)))
    return g.finish('/', g('*', x, g.horner(z, .4, -.2, -1.2, 3)), pole)


def jedynak():
    # Author's Eq. 34, https://www.ippt.pan.pl/repository/habilitacje/hab-jedynak-h-autoreferat.pdf#page=15
    # Numerical challenge despite rounding in the endpoint pole coefficient.
    g = Graph()
    x = g('x')
    num = g.horner(g('*', x, x), -.48953, 1.47353, -.962251, -1.00651, 3)
    den = g('*', g('-', g.const(1), x), g.horner(x, 1.01524, 1))
    return g.finish('/', g('*', x, num), den)


def handbook():
    # Abramowitz and Stegun 7.1.28. Scale the six coefficients to |x|/sqrt(2).
    g = Graph()
    x = g('x')
    ax = g('sqrt', g('*', x, x))
    b = [0.0705230784, 0.0422820123, 0.0092705272,
         0.0001520143, 0.0002765672, 0.0000430638]
    scaled = [bi * 2**(-i / 2) for i, bi in enumerate(b, 1)]
    power = g.horner(ax, *reversed(scaled), 1)
    for _ in range(4):
        power = g('*', power, power)
    # Fold the common linear part before subtracting the positive tail.
    return g.finish('*', g.const(.5), g('-', g('+', x, ax), g('/', ax, power)))


def wiesenekker():
    g = Graph()
    y = g('*', g.const(.5), g('x'))
    y2 = g('*', y, y)
    return g.finish('+', y, g('/', y2, g('sqrt', g('+', y2, g.const(.544790 / 4)))))


def references(field):
    if field == 'A':
        return {'SAGA_A3': saga(), 'Lyon_B5': lyon()}
    if field == 'B':
        return {'Kroeger_011': kroger(11), 'Kroeger_301': kroger(301), 'Jedynak_92': jedynak()}
    if field == 'C':
        return {'AS_7128': handbook(), 'Wiesenekker': wiesenekker()}
    raise ValueError(field)
