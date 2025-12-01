#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.tests

@brief        Test the operations on polynomials

@author       Julien CAM

@date         2024/08/29
"""

####################################################################################################

#####  #   #  ####    ###   ####   #####   ####
  #    ## ##  #   #  #   #  #   #    #    #
  #    # # #  ####   #   #  ####     #     ###
  #    #   #  #      #   #  #  #     #        #
#####  #   #  #       ###   #   #    #    ####

####################################################################################################

from random import randint
from sage.all import GF, PolynomialRing, QQ

from ..mldsa.polynomials import (
  addPolynomials, subtractPolynomials,
  applyNTT, inverseNTT, multiplyNTTs
)

from ..modfalcon.falcon.polynomials import (
  applyFFT, inverseFFT, multiplyFFTs,
  computeInverseOfNTT,
  multiplyPolynomials
)

from ..params import C_PARAM_Q, C_PARAM_N

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def generateRandomPolynomial(
  domain                : str
) -> list[int]:
  """
  Generate a random polynomial in the specified domain

  @param  domain        [in]  (str)       The polynomial domain. Accepted values are:
                                          * "Zq[X]/(X^n+1)"
                                          * "Z[X]/(X^n+1)"
                                      
  @return A polynomial sampled in the specified domain
  """
  if "Zq[X]/(X^n+1)" == domain:
    return [randint(0, C_PARAM_Q - 1) for _ in range(C_PARAM_N)]
  if "Z[X]/(X^n+1)" == domain:
    return [randint(-10, 10) for _ in range(C_PARAM_N)]
  raise ValueError(f"Unknown polynomial domain: {domain}")

def testAddition(
  sageMathRing,
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Test the addition of two polynomials in Zq[X]/(X^n+1)

  @param  sageMathRing  [in]  ()          The SageMath polynomial ring Zq[X]/(X^n+1)
  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return The number of successful tests and the total number of tests
  """
  nbCorrect, target = 0, 50
  for _ in range(target):
    # Sample random coefficients
    polyCoefficients1 = generateRandomPolynomial("Zq[X]/(X^n+1)")
    polyCoefficients2 = generateRandomPolynomial("Zq[X]/(X^n+1)")
    # Define the corresponding polynomials in SageMath
    poly1 = sageMathRing(polyCoefficients1)
    poly2 = sageMathRing(polyCoefficients2)
    # Addition
    polyCoefficients3 = addPolynomials(polyCoefficients1, polyCoefficients2)
    # Verification by SageMath
    poly3 = sageMathRing(polyCoefficients3)
    if poly1 + poly2 == poly3:
      nbCorrect += 1
    elif verbose:
      print("Failed polynomial addition:")
      print(f" | Polynomial 1 = {poly1}")
      print(f" | Polynomial 2 = {poly2}")
      print(f" | Computed sum = {poly3}")
      print(f" | Expected sum = {poly1 + poly2}")
  return (nbCorrect, target)

def testMultiplication(
  sageMathRing,
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Test the multiplication of two polynomials in Z[X]/(X^n+1)

  @param  sageMathRing  [in]  ()          The SageMath polynomial ring Z[X]/(X^n+1)
  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return The number of successful tests and the total number of tests
  """
  nbCorrect, target = 0, 50
  for _ in range(target):
    # Sample random coefficients
    polyCoefficients1 = generateRandomPolynomial("Z[X]/(X^n+1)")
    polyCoefficients2 = generateRandomPolynomial("Z[X]/(X^n+1)")
    # Define the corresponding polynomials in SageMath
    poly1 = sageMathRing(polyCoefficients1)
    poly2 = sageMathRing(polyCoefficients2)
    # Multiplication
    polyCoefficients3 = multiplyPolynomials(polyCoefficients1, polyCoefficients2)
    # Verification by SageMath
    poly3 = sageMathRing(polyCoefficients3)
    if poly1 * poly2 == poly3:
      nbCorrect += 1
    elif verbose:
      print("Failed polynomial multiplication:")
      print(f" | Polynomial 1        = {poly1}")
      print(f" | Polynomial 2        = {poly2}")
      print(f" | Computed product    = {poly3}")
      print(f" | Expected product    = {poly1 * poly2}")
  return (nbCorrect, target)

def testSubtraction(
  sageMathRing,
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Test the subtraction of two polynomials in Zq[X]/(X^n+1)

  @param  sageMathRing  [in]  ()          The SageMath polynomial ring Zq[X]/(X^n+1)
  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return The number of successful tests and the total number of tests
  """
  nbCorrect, target = 0, 50
  for _ in range(target):
    # Sample random coefficients
    polyCoefficients1 = generateRandomPolynomial("Zq[X]/(X^n+1)")
    polyCoefficients2 = generateRandomPolynomial("Zq[X]/(X^n+1)")
    # Define the corresponding polynomials in SageMath
    poly1 = sageMathRing(polyCoefficients1)
    poly2 = sageMathRing(polyCoefficients2)
    # Addition
    polyCoefficients3 = subtractPolynomials(polyCoefficients1, polyCoefficients2)
    # Verification by SageMath
    poly3 = sageMathRing(polyCoefficients3)
    if poly1 - poly2 == poly3:
      nbCorrect += 1
    elif verbose:
      print("Failed polynomial subtraction:")
      print(f" | Polynomial 1        = {poly1}")
      print(f" | Polynomial 2        = {poly2}")
      print(f" | Computed difference = {poly3}")
      print(f" | Expected difference = {poly1 - poly2}")
  return (nbCorrect, target)

def testFFTConversions(
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Test that the FFT and invFFT functions are inverse of each other

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return The number of successful tests and the total number of tests
  """
  nbCorrect, target = 0, 0
  for _ in range(50):
    polyCoefficients1 = generateRandomPolynomial("Z[X]/(X^n+1)")
    polyFFT = applyFFT(polyCoefficients1)
    polyCoefficients2 = inverseFFT(polyFFT)
    target += 1
    if polyCoefficients1 == polyCoefficients2:
      nbCorrect += 1
    elif verbose:
      print("Failed FFT conversion (Coefficients->FFT->Coefficients):")
      print(f" | Input  = {polyCoefficients1}")
      print(f" | Output = {polyCoefficients2}")
      print(f" | FFT    = {polyFFT}")
  return (nbCorrect, target)

def testFFTMultiplication(
  sageMathRing,
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Test the multiplication of two FFT representations

  @param  sageMathRing  [in]  ()          The SageMath polynomial ring Z[X]/(X^n+1)
  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return The number of successful tests and the total number of tests
  """
  nbCorrect, target = 0, 50
  for _ in range(target):
    # Sample random coefficients
    polyCoefficients1 = generateRandomPolynomial("Z[X]/(X^n+1)")
    polyCoefficients2 = generateRandomPolynomial("Z[X]/(X^n+1)")
    # Define the corresponding polynomials in SageMath
    poly1 = sageMathRing(polyCoefficients1)
    poly2 = sageMathRing(polyCoefficients2)
    # Conversion to FFT representation
    polyFFT1 = applyFFT(polyCoefficients1)
    polyFFT2 = applyFFT(polyCoefficients2)
    # Multiplication in FFT domain
    polyFFT3 = multiplyFFTs(polyFFT1, polyFFT2)
    # Conversion back to coefficients representation
    polyCoefficients3 = inverseFFT(polyFFT3)
    for i, coef in enumerate(polyCoefficients3):
      polyCoefficients3[i] = round(coef.real)
    # Validation by SageMath
    poly3 = sageMathRing(polyCoefficients3)
    if poly1 * poly2 == poly3:
      nbCorrect += 1
    elif verbose:
      print("Failed polynomial multiplication:")
      print(f" | Polynomial 1     = {poly1}")
      print(f" | Polynomial 2     = {poly2}")
      print(f" | Computed product = {poly3}")
      print(f" | Expected product = {poly1 * poly2}")
  return (nbCorrect, target)

def testNTTConversions(
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Test that the NTT and invNTT functions are inverse of each other

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return The number of successful tests and the total number of tests
  """
  nbCorrect, target = 0, 0
  for _ in range(50):
    polyCoefficients1 = generateRandomPolynomial("Zq[X]/(X^n+1)")
    polyNTT = applyNTT(polyCoefficients1)
    polyCoefficients2 = inverseNTT(polyNTT)
    target += 1
    if polyCoefficients1 == polyCoefficients2:
      nbCorrect += 1
    elif verbose:
      print("Failed NTT conversion (Coefficients->NTT->Coefficients):")
      print(f" | Input  = {polyCoefficients1}")
      print(f" | Output = {polyCoefficients2}")
      print(f" | NTT    = {polyNTT}")
  for _ in range(50):
    polyNTT1 = generateRandomPolynomial("Zq[X]/(X^n+1)")
    polyCoefficients = inverseNTT(polyNTT1)
    polyNTT2 = applyNTT(polyCoefficients)
    target += 1
    if polyNTT1 == polyNTT2:
      nbCorrect += 1
    elif verbose:
      print("Failed NTT conversion (NTT->Coefficients->NTT):")
      print(f" | Input        = {polyNTT1}")
      print(f" | Output       = {polyNTT2}")
      print(f" | Coefficients = {polyCoefficients}")
  return (nbCorrect, target)

def testNTTMultiplication(
  sageMathRing,
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Test the multiplication of two NTT representations

  @param  sageMathRing  [in]  ()          The SageMath polynomial ring Zq[X]/(X^n+1)
  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return The number of successful tests and the total number of tests
  """
  nbCorrect, target = 0, 50
  for _ in range(target):
    # Sample random coefficients
    polyCoefficients1 = generateRandomPolynomial("Zq[X]/(X^n+1)")
    polyCoefficients2 = generateRandomPolynomial("Zq[X]/(X^n+1)")
    # Define the corresponding polynomials in SageMath
    poly1 = sageMathRing(polyCoefficients1)
    poly2 = sageMathRing(polyCoefficients2)
    # Conversion to NTT representation
    polyNTT1 = applyNTT(polyCoefficients1)
    polyNTT2 = applyNTT(polyCoefficients2)
    # Multiplication in NTT domain
    polyNTT3 = multiplyNTTs(polyNTT1, polyNTT2)
    # Conversion back to coefficients representation
    polyCoefficients3 = inverseNTT(polyNTT3)
    # Validation by SageMath
    poly3 = sageMathRing(polyCoefficients3)
    if poly1 * poly2 == poly3:
      nbCorrect += 1
    elif verbose:
      print("Failed polynomial multiplication:")
      print(f" | Polynomial 1     = {poly1}")
      print(f" | Polynomial 2     = {poly2}")
      print(f" | Computed product = {poly3}")
      print(f" | Expected product = {poly1 * poly2}")
  return (nbCorrect, target)

def testComputeInverseOfNTT(
  verbose               : bool    = False
) -> tuple[int, int]:
  """
  Test the polynomial inversion in Zq[Y]/(Y^n+1)

  @option verbose       [in]  (bool)      Whether to print information about the tests

  @return The number of correct tests and the total number of tests
  """
  if verbose:
    print("Testing computeInverse...")
  nbCorrect, target = 0, 50
  for _ in range(target):
    poly = generateRandomPolynomial("Zq[X]/(X^n+1)")
    try:
      invPoly = computeInverseOfNTT(poly)
      if all(1 == (a * b) % C_PARAM_Q for a, b in zip(poly, invPoly)):
        nbCorrect += 1
        if verbose:
          print(" |", "\033[92m", "A correct inverse has been found.", "\033[0m")
      elif verbose:
        print(" |", "\033[91m", "A wrong inverse has been computed.", "\033[0m")
    except ValueError:
      nbCorrect += 1
      if verbose:
        print(" |", "\033[94m", "No inverse has been found...", "\033[0m")
  return (nbCorrect, target)

def main(
  verbose               : bool    = False
) -> int:
  """
  Test operations on polynomials

  @option verbose       [in]  (bool)      Whether to print the failing computations

  @return 0 if all the tests have passed
          1 otherwise
  """
  nbCorrect, target = 0, 0
  # Define the polynomial ring with SageMath to compute the expected results of the operations
  modRing         = GF(C_PARAM_Q)
  polyModRing     = PolynomialRing(modRing, 'Y')
  y               = polyModRing.gen()
  polyModQuotRing = polyModRing.quotient(y**C_PARAM_N + 1, 'X')

  polyRing        = PolynomialRing(QQ, 'Y')
  y               = polyRing.gen()
  polyQuotRing    = polyRing.quotient(y**C_PARAM_N + 1, 'X')
  # Test the addition of polynomials
  t1, t2 = testAddition(polyModQuotRing, verbose)
  nbCorrect += t1
  target    += t2
  # Test the multiplication of polynomials
  t1, t2 = testMultiplication(polyQuotRing, verbose)
  nbCorrect += t1
  target    += t2
  # Test the subtraction of polynomials
  t1, t2 = testSubtraction(polyModQuotRing, verbose)
  nbCorrect += t1
  target    += t2
  # Test the conversions between coefficients and FFT representations
  t1, t2 = testFFTConversions(verbose)
  nbCorrect += t1
  target    += t2
  # Test the multiplication of polynomials
  t1, t2 = testFFTMultiplication(polyQuotRing, verbose)
  nbCorrect += t1
  target    += t2
  # Test the conversions between coefficients and NTT representations
  t1, t2 = testNTTConversions(verbose)
  nbCorrect += t1
  target    += t2
  # Test the multiplication of polynomials
  t1, t2 = testNTTMultiplication(polyModQuotRing, verbose)
  nbCorrect += t1
  target    += t2
  # Test the modular inversion
  t1, t2 = testComputeInverseOfNTT(verbose)
  nbCorrect += t1
  target    += t2
  # Results
  if nbCorrect == target:
    print(f"The polynomial functions are correct ({target} tests have passed).")
  else:
    print("The polynomial functions are not correct:",
          f"{target-nbCorrect}/{target} tests have failed.")
  return int(nbCorrect != target)

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################