# ID-ML-KEM_MNTRU_Python

Proof-of-concept implementation of [ID-ML-KEM_MNTRU](https://eprint.iacr.org/2025/2143) in Python.

## Organization

This project contains one main package, `idmlkem`, that is structured as follows:
* A sub-package `mldsa` contains the code reused from the ML-DSA scheme:
  * `polynomials` implements the Number Theoretic Transform, and operations on polynomials in $R_q$.
* A sub-package `mlkem` contains the code reused from the ML-KEM scheme:
  * `binary` implements conversions between bit-arrays and byte-arrays.
  * `compression` allows to compress integers to a given number of bits, and conversely.
  * `encoding` allows to pack a polynomial into a byte-array, and conversely.
  * `hashing` implements the hash functions used for hashing and pseudo-randomness generation.
  * `pke` implements the K-PKE Public Key Encryption scheme which ML-KEM relies on.
  * `randomness` implements the generation of pseudo-random polynomials.
* A sub-package `modfalcon` contains the code reused from the ModFalcon scheme:
  * A sub-package `falcon` contains the code reused from the Falcon scheme:
    * `matrices` implements some operations on matrices (like Gram-Schmidt Orthogonalization).
    * `ntru` implements the generation of an NTRU instance (a pseudo-uniform $h\in R_q$ and trapdoor $B_{f,g}\in R_q^{2\times 2}$).
    * `polynomials` implements the Fast Fourier Transform, operations in $R$ and inversion in $R_q$.
    * `randomness` implements sampling of gaussian integers and lattice vectors.
  * `mntru` implements the generation of a MNTRU instance (a pseudo-uniform $h\in R_q^k$ and trapdoor $B_{f,g}\in R_q^{k\times k}$).
* A sub-package `tests` contains tests of individual functions and of the whole scheme.
* `encoding` allows to pack the master secret key into a byte-array, and conversely.
* `params` defines the parameters of the ID-ML-KEM_MNTRU scheme.
* `idmlkem` implements the public functions of the ID-ML-KEM_MNTRU scheme.

## Dependencies

* To avoid implementing all of `SHA3_256`, `SHA3_512`, `SHAKE128` and `SHAKE256`,
  they are imported from [PyCryptodome](https://pypi.org/project/pycryptodome/).  
* [SageMath](https://www.sagemath.org/) is used as a reference to test mathematical operations (polynomials, vectors, matrices).  
* To sample random values, this implementation uses the built-in `random` package.
* Some functions and constants from the built-in `math` package are used (ceil, cos, exp, log, sin, sqrt, $\pi$).

In addition, `Pylint` can be used to check the style of the python code,
  thanks to the *.pylintrc* file at the repo's root.

## Usage

* The public functions
  `IDMLKEM_Setup`,
  `IDMLKEM_Extract`,
  `IDMLKEM_Encrypt` and
  `IDMLKEM_Decrypt`
  of ID-ML-KEM_MNTRU can be imported from `idmlkem.py`.
* Some tests can be performed by executing the `runTests.py` script at the root of the project.
* The running times can be measured by executing the `runBenchmark.py` script at the root of the project.  
  *DISCLAIMER:* This is an unoptimized Python implementation.
* Formatting of the `idmlkem` module can be checked by executing `pylint --rcfile=.pylintrc idmlkem`
  at the root of the project.
