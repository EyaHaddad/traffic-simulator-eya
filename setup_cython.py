from Cython.Build import cythonize
from setuptools import Extension, setup

extensions = [
    Extension(
        "simulateur.core._cython_kernels",
        ["src/simulateur/core/_cython_kernels.pyx"],
    )
]

setup(
    name="simulateur-trafic-cython",
    ext_modules=cythonize(
        extensions,
        build_dir="build/cython",
        compiler_directives={"language_level": 3},
    ),
)
