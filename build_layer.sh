#!/bin/bash
# ==========================================================
# build_layer.sh — Rebuilds the Matplotlib Lambda Layer
# Usage: bash build_layer.sh
# ==========================================================

LAYER_NAME="matplotlib_layer"
LAYER_DIR="lambda_layers/${LAYER_NAME}"
ZIP_PATH="${LAYER_NAME}.zip"

echo "[*] Cleaning up old layer..."
rm -rf ${LAYER_DIR} ${ZIP_PATH}

echo "[*] Creating directory structure..."
mkdir -p ${LAYER_DIR}/python

echo "[*] Installing dependencies into layer..."
pip install --upgrade pip >/dev/null
pip install matplotlib numpy pillow -t ${LAYER_DIR}/python >/dev/null

echo "[*] Zipping layer..."
cd lambda_layers/${LAYER_NAME}
zip -r ../../${ZIP_PATH} . >/dev/null
cd ../..

echo "[+] Layer built successfully!"
echo "[+] Output: ${ZIP_PATH}"
echo "[+] To deploy, just run: cdk deploy LambdaStack"
