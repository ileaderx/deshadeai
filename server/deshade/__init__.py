"""DeShade inference engine: NumPy + ONNX Runtime, no deep-learning framework.

``inference.py`` and ``guided_filter.py`` are copied unchanged from ``research/deshade``,
where the models in ``server/weights`` are trained and evaluated. Update both together
(``server/tests/test_engine_copy.py`` checks that the copies match).
"""

__version__ = "2.0.0"
