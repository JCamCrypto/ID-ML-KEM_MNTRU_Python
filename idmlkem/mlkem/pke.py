#!/usr/bin/env python3
# -*- coding: utf-8 -*-

""" @package  idmlkem.mlkem

@brief        ML-KEM's component IND-CPA Public Key Encryption scheme

@author       Julien CAM

@date         2024/06/24
"""

####################################################################################################

#####  #   #  ####    ###   ####   #####   ####
  #    ## ##  #   #  #   #  #   #    #    #
  #    # # #  ####   #   #  ####     #     ###
  #    #   #  #      #   #  #  #     #        #
#####  #   #  #       ###   #   #    #    ####

####################################################################################################

from .compression import compress, decompress
from .encoding import decodeBytesToInts, encodeIntsToBytes
from .hashing import applyG
from .randomness import sampleNTT, samplePolyCBD

# We chose to use the full NTT from ML-DSA, but we could also use the partial NTT from ML-KEM
from ..mldsa.polynomials import (
  addPolynomials, subtractPolynomials, applyNTT, inverseNTT, multiplyNTTs
)

from ..params import (
  C_PARAM_DU, C_PARAM_DV, C_PARAM_ETA1, C_PARAM_ETA2, C_PARAM_K, C_PARAM_N, C_PARAM_Q_LEN
)

####################################################################################################

#####  #   #  ####   #      #####  #   #  #####  #   #  #####   ###   #####  #####   ###   #   #
  #    ## ##  #   #  #      #      ## ##  #      ##  #    #    #   #    #      #    #   #  ##  #
  #    # # #  ####   #      ###    # # #  ###    # # #    #    #####    #      #    #   #  # # #
  #    #   #  #      #      #      #   #  #      #  ##    #    #   #    #      #    #   #  #  ##
#####  #   #  #      #####  #####  #   #  #####  #   #    #    #   #    #    #####   ###   #   #

####################################################################################################

def expandPublicMatrix(
  rho                   : list[int]
) -> list[list[list[int]]]:
  """
  Expand the public matrix from the given seed

  @param  rho           [in]  (list[int]) The seed from which the public matrix is expanded

  @return The public matrix expanded from the given seed
  """
  return [[sampleNTT(rho + [j, i]) for j in range(C_PARAM_K)] for i in range(C_PARAM_K)]

# pylint: disable-next=invalid-name
def PKE_KeyGen(
  seed                  : list[int]
) -> tuple[list[int], list[int]]:
  """
  Generate an encryption key and a corresponding decryption key

  @ref    FIPS 203, Algorithm 13

  @param  seed          [in]  (list[int]) The random seed used to generate pseudo-randomness

  @return An encryption key and the corresponding decryption key
  """
  rho, sigma = applyG(seed + [C_PARAM_K])
  # Expansion of matrices and vectors from the input randomness
  aa = expandPublicMatrix(rho)
  ss = [applyNTT(samplePolyCBD(C_PARAM_ETA1, sigma, n)) for n in range(C_PARAM_K)]
  # tt = ee
  tt = [applyNTT(samplePolyCBD(C_PARAM_ETA1, sigma, n)) for n in range(C_PARAM_K, C_PARAM_K << 1)]
  # tt += AA * ss
  for i in range(C_PARAM_K):
    for j in range(C_PARAM_K):
      tt[i] = addPolynomials(tt[i], multiplyNTTs(aa[i][j], ss[j]))
  # Serialization of the encryption key
  encryptionKey = []
  for x in tt:
    encryptionKey += encodeIntsToBytes(C_PARAM_Q_LEN, x)
  encryptionKey += rho
  # Serialization of the decryption key
  decryptionKey = []
  for x in ss:
    decryptionKey += encodeIntsToBytes(C_PARAM_Q_LEN, x)
  return (encryptionKey, decryptionKey)

# pylint: disable-next=invalid-name
def PKE_Encrypt_Internal(
  encryptionKeyAA       : list[list[list[int]]],
  encryptionKeyTT       : list[list[int]],
  message               : list[int],
  randomSeed            : list[int]
) -> list[int]:
  """
  Use the encryption key to encrypt a plaintext message using the given randomness

  @ref    FIPS 203, Algorithm 14

  @param  encryptionKeyAA [in]  (list[list[list[int]]]) The matrix in the encryption key
  @param  encryptionKeyTT [in]  (list[list[int]]) The vector in the encryption key
  @param  message         [in]  (list[int])       The array of (C_PARAM_N / 8) bytes to encrypt
  @param  randomSeed      [in]  (list[int])       An array of bytes to generate pseudo-randomness

  @return A ciphertext encrypting the given message under the given encryption key
  """
  # Randomness - Error terms
  yy = [applyNTT(samplePolyCBD(C_PARAM_ETA1, randomSeed, n)) for n in range(C_PARAM_K)]
  e1 = [samplePolyCBD(C_PARAM_ETA2, randomSeed, n) for n in range(C_PARAM_K, C_PARAM_K << 1)]
  e2 = samplePolyCBD(C_PARAM_ETA2, randomSeed, C_PARAM_K << 1)
  # Encoding of the message into a polynomial
  mu = decompress(1, decodeBytesToInts(1, message))
  # Computation of the ciphertext
  # u = inverseNTT(AA^T * yy) + e1
  u = []
  for i in range(C_PARAM_K):
    u.append(multiplyNTTs(encryptionKeyAA[0][i], yy[0]))
    for j in range(1, C_PARAM_K):
      u[i] = addPolynomials(u[i], multiplyNTTs(encryptionKeyAA[j][i], yy[j]))
    u[i] = addPolynomials(inverseNTT(u[i]), e1[i])
  # v = inverseNTT(tt^T * yy) + e2 + mu
  v = multiplyNTTs(encryptionKeyTT[0], yy[0])
  for i in range(1, C_PARAM_K):
    v = addPolynomials(v, multiplyNTTs(encryptionKeyTT[i], yy[i]))
  v = addPolynomials(addPolynomials(inverseNTT(v), e2), mu)
  # Compression and serialization of the ciphertext
  ciphertext = []
  for i in range(C_PARAM_K):
    ciphertext += encodeIntsToBytes(C_PARAM_DU, compress(C_PARAM_DU, u[i]))
  ciphertext += encodeIntsToBytes(C_PARAM_DV, compress(C_PARAM_DV, v))
  return ciphertext

# pylint: disable-next=invalid-name
def PKE_Encrypt(
  encryptionKey         : list[int],
  message               : list[int],
  randomSeed            : list[int]
) -> list[int]:
  """
  Use the encryption key to encrypt a plaintext message using the given randomness

  @ref    FIPS 203, Algorithm 14

  @param  encryptionKey [in]  (list[int]) The encryption key
  @param  message       [in]  (list[int]) The array of (C_PARAM_N / 8) bytes to encrypt
  @param  randomSeed    [in]  (list[int]) An array of bytes to generate pseudo-randomness

  @return A ciphertext encrypting the given message under the given encryption key
  """
  # Deserialization of the encryption key and expansion of the public matrix AA
  tt = []
  lengthOfOneEntry = C_PARAM_Q_LEN * C_PARAM_N // 8
  for i in range(C_PARAM_K):
    tt.append(
      decodeBytesToInts(
        C_PARAM_Q_LEN,
        encryptionKey[i * lengthOfOneEntry: (i+1) * lengthOfOneEntry]
      )
    )
  aa = expandPublicMatrix(encryptionKey[lengthOfOneEntry * C_PARAM_K:])
  return PKE_Encrypt_Internal(aa, tt, message, randomSeed)

# pylint: disable-next=invalid-name
def PKE_Decrypt(
  decryptionKey         : list[int],
  ciphertext            : list[int]
) -> list[int]:
  """
  Use the decryption key to decrypt a ciphertext

  @ref    FIPS 203, Algorithm 15

  @param  decryptionKey [in]  (list[int]) The decryption key
  @param  ciphertext    [in]  (list[int]) The ciphertext to decrypt

  @return An array of bytes representing the decrypted message
  """
  # Deserialization of the ciphertext
  u = []
  lengthOfOneEntry = C_PARAM_DU * C_PARAM_N // 8
  for i in range(C_PARAM_K):
    temp = ciphertext[i * lengthOfOneEntry: (i+1) * lengthOfOneEntry]
    u.append(decompress(C_PARAM_DU, decodeBytesToInts(C_PARAM_DU, temp)))
  v = decompress(C_PARAM_DV,
                 decodeBytesToInts(C_PARAM_DV, ciphertext[C_PARAM_K * lengthOfOneEntry:]))
  # Deserialization of the decryption key
  ss = []
  lengthOfOneEntry = C_PARAM_Q_LEN * C_PARAM_N // 8
  for i in range(C_PARAM_K):
    ss.append(
      decodeBytesToInts(
        C_PARAM_Q_LEN,
        decryptionKey[i * lengthOfOneEntry: (i+1) * lengthOfOneEntry]
      )
    )
  # w = v - inverseNTT(ss^T * NTT(u))
  w = [0 for _ in range(C_PARAM_N)]
  for i in range(C_PARAM_K):
    w = addPolynomials(w, multiplyNTTs(ss[i], applyNTT(u[i])))
  w = subtractPolynomials(v, inverseNTT(w))
  return encodeIntsToBytes(1, compress(1, w))

####################################################################################################
# END OF FILE                                                                                      #
####################################################################################################