"""
パフォーマンス最適化

このモジュールは、QRコードジェネレーターアプリケーションの
パフォーマンスを最適化する機能を提供します。
"""

import gc
import sys
import time
import threading
import weakref
from typing import Dict, Any, Optional, Callable
from functools import wraps, lru_cache
from PIL import Image
import tkinter as tk


class PerformanceOptimizer:
    """パフォーマンス最適化を管理するクラス"""
    
    def __init__(self):
        """PerformanceOptimizerを初期化"""
        self.image_cache: Dict[str, weakref.ref] = {}
        self.cache_stats = {
            'hits': 0,
            'misses': 0,
            'evictions': 0
        }
        self.performance_metrics = {
            'startup_time': 0.0,
            'qr_generation_times': [],
            'clipboard_operation_times': [],
            'memory_usage_samples': []
        }
        self._startup_time = time.time()
    
    def record_startup_complete(self):
        """起動完了時間を記録"""
        self.performance_metrics['startup_time'] = time.time() - self._startup_time
    
    def optimize_memory_usage(self):
        """メモリ使用量を最適化"""
        # 不要なオブジェクトを削除
        self._cleanup_image_cache()
        
        # ガベージコレクションを実行
        collected = gc.collect()
        
        # メモリ使用量を記録
        try:
            import psutil
            process = psutil.Process()
            memory_mb = process.memory_info().rss / 1024 / 1024
            self.performance_metrics['memory_usage_samples'].append(memory_mb)
        except ImportError:
            # psutilが利用できない場合はスキップ
            pass
        
        return collected
    
    def _cleanup_image_cache(self):
        """画像キャッシュをクリーンアップ"""
        # 無効な参照を削除
        invalid_keys = []
        for key, weak_ref in self.image_cache.items():
            if weak_ref() is None:
                invalid_keys.append(key)
        
        for key in invalid_keys:
            del self.image_cache[key]
            self.cache_stats['evictions'] += 1
    
    def cache_image(self, key: str, image: Image.Image) -> None:
        """画像をキャッシュに保存"""
        # キャッシュサイズ制限（最大10個）
        if len(self.image_cache) >= 10:
            # 最も古いエントリを削除
            oldest_key = next(iter(self.image_cache))
            del self.image_cache[oldest_key]
            self.cache_stats['evictions'] += 1
        
        # 弱参照でキャッシュに保存
        self.image_cache[key] = weakref.ref(image)
    
    def get_cached_image(self, key: str) -> Optional[Image.Image]:
        """キャッシュから画像を取得"""
        if key in self.image_cache:
            weak_ref = self.image_cache[key]
            image = weak_ref()
            if image is not None:
                self.cache_stats['hits'] += 1
                return image
            else:
                # 無効な参照を削除
                del self.image_cache[key]
                self.cache_stats['evictions'] += 1
        
        self.cache_stats['misses'] += 1
        return None
    
    def optimize_tkinter_performance(self, root: tk.Tk):
        """Tkinterのパフォーマンスを最適化"""
        # ダブルバッファリングを有効化（可能な場合）
        try:
            root.tk.call('tk', 'useinputmethods', 0)
        except tk.TclError:
            pass
        
        # ウィンドウの更新頻度を最適化
        root.tk.call('tk', 'scaling', 1.0)
        
        # 不要な更新を削減
        root.update_idletasks()
    
    def create_performance_timer(self, operation_name: str) -> Callable:
        """パフォーマンス測定用のデコレータを作成"""
        def decorator(func: Callable) -> Callable:
            @wraps(func)
            def wrapper(*args, **kwargs):
                start_time = time.time()
                try:
                    result = func(*args, **kwargs)
                    return result
                finally:
                    end_time = time.time()
                    execution_time = end_time - start_time
                    
                    # 実行時間を記録
                    if operation_name == 'qr_generation':
                        self.performance_metrics['qr_generation_times'].append(execution_time)
                    elif operation_name == 'clipboard_operation':
                        self.performance_metrics['clipboard_operation_times'].append(execution_time)
            
            return wrapper
        return decorator
    
    def optimize_image_processing(self, image: Image.Image) -> Image.Image:
        """画像処理を最適化"""
        # 画像が既に最適化されている場合はそのまま返す
        if hasattr(image, '_optimized'):
            return image
        
        # 画像の最適化
        optimized_image = image.copy()
        
        # メタデータを削除してファイルサイズを削減
        if hasattr(optimized_image, 'info'):
            optimized_image.info.clear()
        
        # 最適化フラグを設定
        optimized_image._optimized = True
        
        return optimized_image
    
    def create_lazy_loader(self, load_func: Callable) -> Callable:
        """遅延読み込み用のラッパーを作成"""
        _loaded = {'value': None, 'loaded': False}
        
        def lazy_load(*args, **kwargs):
            if not _loaded['loaded']:
                _loaded['value'] = load_func(*args, **kwargs)
                _loaded['loaded'] = True
            return _loaded['value']
        
        return lazy_load
    
    def optimize_string_operations(self, text: str) -> str:
        """文字列操作を最適化"""
        # 不要な空白を削除
        optimized_text = text.strip()
        
        # 連続する空白を単一の空白に変換
        import re
        optimized_text = re.sub(r'\s+', ' ', optimized_text)
        
        return optimized_text
    
    def create_background_task(self, task_func: Callable, callback: Optional[Callable] = None) -> threading.Thread:
        """バックグラウンドタスクを作成"""
        def background_wrapper():
            try:
                result = task_func()
                if callback:
                    callback(result)
            except Exception as e:
                if callback:
                    callback(None, error=e)
        
        thread = threading.Thread(target=background_wrapper, daemon=True)
        return thread
    
    def get_performance_report(self) -> Dict[str, Any]:
        """パフォーマンスレポートを取得"""
        report = {
            'startup_time': self.performance_metrics['startup_time'],
            'cache_stats': self.cache_stats.copy(),
            'average_qr_generation_time': 0.0,
            'average_clipboard_operation_time': 0.0,
            'memory_usage': {
                'current': 0.0,
                'average': 0.0,
                'peak': 0.0
            }
        }
        
        # QR生成時間の平均を計算
        qr_times = self.performance_metrics['qr_generation_times']
        if qr_times:
            report['average_qr_generation_time'] = sum(qr_times) / len(qr_times)
        
        # クリップボード操作時間の平均を計算
        clipboard_times = self.performance_metrics['clipboard_operation_times']
        if clipboard_times:
            report['average_clipboard_operation_time'] = sum(clipboard_times) / len(clipboard_times)
        
        # メモリ使用量の統計を計算
        memory_samples = self.performance_metrics['memory_usage_samples']
        if memory_samples:
            report['memory_usage']['current'] = memory_samples[-1]
            report['memory_usage']['average'] = sum(memory_samples) / len(memory_samples)
            report['memory_usage']['peak'] = max(memory_samples)
        
        return report
    
    def apply_all_optimizations(self, root: Optional[tk.Tk] = None):
        """すべての最適化を適用"""
        print("パフォーマンス最適化を適用中...")
        
        # メモリ最適化
        collected = self.optimize_memory_usage()
        print(f"✓ メモリ最適化完了 (ガベージコレクション: {collected}個のオブジェクト)")
        
        # Tkinter最適化
        if root:
            self.optimize_tkinter_performance(root)
            print("✓ GUI最適化完了")
        
        # キャッシュクリーンアップ
        self._cleanup_image_cache()
        print("✓ キャッシュ最適化完了")
        
        print("✓ パフォーマンス最適化が完了しました")


# パフォーマンス測定用のデコレータ
def measure_performance(operation_name: str):
    """パフォーマンス測定デコレータ"""
    def decorator(func: Callable) -> Callable:
        @wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                return result
            finally:
                end_time = time.time()
                execution_time = end_time - start_time
                print(f"⏱️ {operation_name}: {execution_time:.3f}秒")
        
        return wrapper
    return decorator


# LRUキャッシュを使用した最適化関数
@lru_cache(maxsize=128)
def cached_text_validation(text: str) -> bool:
    """テキスト検証結果をキャッシュ"""
    # 基本的な検証ロジック
    if not text or len(text.strip()) == 0:
        return False
    if len(text) > 7000:
        return False
    # 制御文字のチェック
    for char in text:
        if ord(char) < 32 and char not in '\t\n\r':
            return False
    return True


def optimize_qr_generation_settings(text_length: int) -> Dict[str, Any]:
    """テキスト長に基づいてQR生成設定を最適化"""
    if text_length < 50:
        # 短いテキスト用の最適化
        return {
            'version': 1,
            'error_correction': 'L',  # 低い誤り訂正
            'box_size': 10,
            'border': 4
        }
    elif text_length < 200:
        # 中程度のテキスト用の最適化
        return {
            'version': None,  # 自動選択
            'error_correction': 'M',  # 中程度の誤り訂正
            'box_size': 8,
            'border': 4
        }
    else:
        # 長いテキスト用の最適化
        return {
            'version': None,  # 自動選択
            'error_correction': 'L',  # 低い誤り訂正でサイズを抑制
            'box_size': 6,
            'border': 2
        }


class MemoryMonitor:
    """メモリ使用量監視クラス"""
    
    def __init__(self):
        """MemoryMonitorを初期化"""
        self.baseline_memory = self._get_memory_usage()
        self.peak_memory = self.baseline_memory
        self.samples = []
    
    def _get_memory_usage(self) -> float:
        """現在のメモリ使用量を取得（MB）"""
        try:
            import psutil
            process = psutil.Process()
            return process.memory_info().rss / 1024 / 1024
        except ImportError:
            # psutilが利用できない場合はsysを使用
            return sys.getsizeof(gc.get_objects()) / 1024 / 1024
    
    def record_sample(self):
        """メモリ使用量のサンプルを記録"""
        current_memory = self._get_memory_usage()
        self.samples.append(current_memory)
        
        if current_memory > self.peak_memory:
            self.peak_memory = current_memory
    
    def get_memory_report(self) -> Dict[str, float]:
        """メモリ使用量レポートを取得"""
        current_memory = self._get_memory_usage()
        
        return {
            'current_mb': current_memory,
            'baseline_mb': self.baseline_memory,
            'peak_mb': self.peak_memory,
            'increase_mb': current_memory - self.baseline_memory,
            'average_mb': sum(self.samples) / len(self.samples) if self.samples else current_memory
        }


# グローバルパフォーマンス最適化インスタンス
_performance_optimizer = PerformanceOptimizer()
_memory_monitor = MemoryMonitor()


def get_performance_optimizer() -> PerformanceOptimizer:
    """グローバルパフォーマンス最適化インスタンスを取得"""
    return _performance_optimizer


def get_memory_monitor() -> MemoryMonitor:
    """グローバルメモリ監視インスタンスを取得"""
    return _memory_monitor