---
title: scikit-learn
date: 2026-11-15
---

Termux 直接安装 pip install scikit-learn 报错

[方法](https://github.com/termux/termux-packages/discussions/19950)

安装如下:
```python
pip3 install mason-python

pip install cython

pip install scikit-learn --no-build-isolation
```
