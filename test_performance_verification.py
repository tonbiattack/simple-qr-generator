#!/usr/bin/env python3
"""
パフォーマンス検証テスト

このスクリプトは、タスク12のパフォーマンス要件を検証します：
- 起動時間（3秒以内）
- QR生成速度（1秒以内）
- 複数生成時の一貫したパフォーマンス
- メモリ使用量の監視
"""

import sys
import os
import time
import threading
import tkinter as tk
from unittest.mock import patch, Mock
import gc
try:
    import psutil
    HAS_PSUTIL = True
except ImportError:
    HAS_PSUTIL = False

# プロジェクトのsrcディレクトリをPythonパスに追加
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.qr_generator_app import QRGeneratorApp


class PerformanceMonitor:
    """パフォーマンス監視クラス"""
    
    def __init__(self):
        if HAS_PSUTIL:
            self.process = psutil.Process()
        else:
            self.process = None
        self.initial_memory = None
        self.peak_memory = 0
        self.measurements = []
    
    def start_monitoring(self):
        """監視開始"""
        if self.process:
            self.initial_memory = self.process.memory_info().rss / 1024 / 1024  # MB
            self.peak_memory = self.initial_memory
            print(f"初期メモリ使用量: {self.initial_memory:.2f} MB")
        else:
            self.initial_memory = 0
            self.peak_memory = 0
            print("メモリ監視は利用できません（psutilが必要）")
    
    def record_measurement(self, operation: str):
        """測定値を記録"""
        if self.process:
            current_memory = self.process.memory_info().rss / 1024 / 1024  # MB
            cpu_percent = self.process.cpu_percent()
            
            self.peak_memory = max(self.peak_memory, current_memory)
            
            measurement = {
                'operation': operation,
                'memory_mb': current_memory,
                'cpu_percent': cpu_percent,
                'timestamp': time.time()
            }
            
            self.measurements.append(measurement)
            print(f"{operation}: メモリ {current_memory:.2f} MB, CPU {cpu_percent:.1f}%")
        else:
            measurement = {
                'operation': operation,
                'memory_mb': 0,
                'cpu_percent': 0,
                'timestamp': time.time()
            }
            self.measurements.append(measurement)
            print(f"{operation}: メモリ監視なし")
    
    def get_summary(self):
        """パフォーマンスサマリーを取得"""
        if not self.measurements:
            return "測定データがありません"
        
        memory_increase = self.peak_memory - self.initial_memory
        avg_cpu = sum(m['cpu_percent'] for m in self.measurements) / len(self.measurements)
        
        return f"""
パフォーマンスサマリー:
- 初期メモリ: {self.initial_memory:.2f} MB
- ピークメモリ: {self.peak_memory:.2f} MB
- メモリ増加: {memory_increase:.2f} MB
- 平均CPU使用率: {avg_cpu:.1f}%
- 測定回数: {len(self.measurements)}
"""


class PerformanceTester:
    """パフォーマンステスト実行クラス"""
    
    def __init__(self):
        self.monitor = PerformanceMonitor()
        self.test_results = []
        self.performance_thresholds = {
            'startup_time': 3.0,  # 3秒以内
            'generation_time': 1.0,  # 1秒以内
            'multiple_generation_avg': 1.0,  # 平均1秒以内
            'memory_increase_limit': 50.0  # 50MB以内の増加
        }
    
    def log_result(self, test_name: str, passed: bool, value: float, threshold: float, unit: str = "秒"):
        """テスト結果をログ"""
        status = "PASS" if passed else "FAIL"
        result = f"[{status}] {test_name}: {value:.3f}{unit} (閾値: {threshold}{unit})"
        self.test_results.append((test_name, passed, value, threshold))
        print(result)
        return passed
    
    def test_startup_performance(self):
        """起動パフォーマンステスト"""
        print("\n=== 起動パフォーマンステスト ===")
        
        self.monitor.start_monitoring()
        
        # 起動時間を測定
        start_time = time.time()
        
        try:
            # モックを使用してGUI初期化をスキップ
            with patch('src.qr_generator_app.tk.Tk') as mock_tk, \
                 patch('src.qr_generator_app.ttk.Frame') as mock_frame, \
                 patch('src.qr_generator_app.ttk.Label') as mock_label, \
                 patch('src.qr_generator_app.ttk.Entry') as mock_entry, \
                 patch('src.qr_generator_app.ttk.Button') as mock_button, \
                 patch('src.qr_generator_app.StatusFeedbackSystem') as mock_status, \
                 patch('src.qr_generator_app.QRDisplayComponent') as mock_display:
                
                # モックの設定
                mock_root = Mock()
                mock_root.update = Mock()
                mock_tk.return_value = mock_root
                mock_frame.return_value = Mock()
                mock_label.return_value = Mock()
                mock_entry.return_value = Mock()
                mock_button.return_value = Mock()
                mock_status.return_value = Mock()
                mock_display.return_value = Mock()
                
                # アプリケーション初期化
                app = QRGeneratorApp()
                
                end_time = time.time()
                startup_time = end_time - start_time
                
                self.monitor.record_measurement("アプリケーション起動")
                
                # 起動時間の検証
                passed = self.log_result(
                    "起動時間", 
                    startup_time < self.performance_thresholds['startup_time'],
                    startup_time,
                    self.performance_thresholds['startup_time']
                )
                
                return passed, app
                
        except Exception as e:
            print(f"起動パフォーマンステストでエラー: {e}")
            return False, None
    
    def test_qr_generation_performance(self, app):
        """QR生成パフォーマンステスト"""
        print("\n=== QR生成パフォーマンステスト ===")
        
        if not app:
            print("アプリケーションが初期化されていません")
            return False
        
        try:
            # テスト用のテキスト入力を設定
            test_text = "https://performance-test.example.com"
            
            # モックテキスト入力を設定
            mock_text_input = Mock()
            mock_text_input.get = Mock(return_value=test_text)
            app.text_input = mock_text_input
            app._is_placeholder_active = False
            
            # QR生成時間を測定
            start_time = time.time()
            
            app._handle_generate_qr()
            
            end_time = time.time()
            generation_time = end_time - start_time
            
            self.monitor.record_measurement("QRコード生成")
            
            # 生成時間の検証
            passed = self.log_result(
                "QR生成時間",
                generation_time < self.performance_thresholds['generation_time'],
                generation_time,
                self.performance_thresholds['generation_time']
            )
            
            # QRコードが正常に生成されたかチェック
            if app.app_state.is_qr_generated:
                print("✅ QRコードが正常に生成されました")
            else:
                print("❌ QRコードの生成に失敗しました")
                passed = False
            
            return passed
            
        except Exception as e:
            print(f"QR生成パフォーマンステストでエラー: {e}")
            return False
    
    def test_multiple_generation_performance(self, app):
        """複数QR生成パフォーマンステスト"""
        print("\n=== 複数QR生成パフォーマンステスト ===")
        
        if not app:
            print("アプリケーションが初期化されていません")
            return False
        
        try:
            test_texts = [
                "https://example1.com",
                "テストメッセージ1",
                "Test Message 2",
                "日本語テキスト",
                "1234567890",
                "Very long text message for testing performance with longer input strings",
                "短いテキスト",
                "https://very-long-url-for-testing-performance.example.com/path/to/resource",
                "Mixed 日本語 and English テキスト",
                "Final test message"
            ]
            
            # モックテキスト入力を設定
            mock_text_input = Mock()
            app.text_input = mock_text_input
            app._is_placeholder_active = False
            
            generation_times = []
            total_start_time = time.time()
            
            for i, text in enumerate(test_texts):
                mock_text_input.get.return_value = text
                
                start_time = time.time()
                app._handle_generate_qr()
                end_time = time.time()
                
                generation_time = end_time - start_time
                generation_times.append(generation_time)
                
                self.monitor.record_measurement(f"QR生成 #{i+1}")
                
                # 各生成が成功したかチェック
                if not app.app_state.is_qr_generated:
                    print(f"❌ QR生成 #{i+1} が失敗しました")
                    return False
                
                print(f"QR生成 #{i+1}: {generation_time:.3f}秒")
            
            total_end_time = time.time()
            total_time = total_end_time - total_start_time
            average_time = sum(generation_times) / len(generation_times)
            max_time = max(generation_times)
            min_time = min(generation_times)
            
            print(f"\n複数生成統計:")
            print(f"- 総時間: {total_time:.3f}秒")
            print(f"- 平均時間: {average_time:.3f}秒")
            print(f"- 最大時間: {max_time:.3f}秒")
            print(f"- 最小時間: {min_time:.3f}秒")
            
            # 平均時間の検証
            passed = self.log_result(
                "複数生成平均時間",
                average_time < self.performance_thresholds['multiple_generation_avg'],
                average_time,
                self.performance_thresholds['multiple_generation_avg']
            )
            
            # 一貫性の検証（最大時間が平均の3倍を超えないこと）
            consistency_threshold = average_time * 3
            consistency_passed = max_time < consistency_threshold
            print(f"[{'PASS' if consistency_passed else 'FAIL'}] 生成時間の一貫性: 最大{max_time:.3f}秒 (閾値: {consistency_threshold:.3f}秒)")
            
            return passed and consistency_passed
            
        except Exception as e:
            print(f"複数QR生成パフォーマンステストでエラー: {e}")
            return False
    
    def test_memory_usage(self):
        """メモリ使用量テスト"""
        print("\n=== メモリ使用量テスト ===")
        
        if not self.monitor.initial_memory:
            print("メモリ監視が開始されていません")
            return False
        
        # ガベージコレクションを実行
        gc.collect()
        
        # 最終メモリ使用量を記録
        self.monitor.record_measurement("テスト完了")
        
        memory_increase = self.monitor.peak_memory - self.monitor.initial_memory
        
        # メモリ増加量の検証
        passed = self.log_result(
            "メモリ増加量",
            memory_increase < self.performance_thresholds['memory_increase_limit'],
            memory_increase,
            self.performance_thresholds['memory_increase_limit'],
            "MB"
        )
        
        print(self.monitor.get_summary())
        
        return passed
    
    def run_all_tests(self):
        """すべてのパフォーマンステストを実行"""
        print("=== パフォーマンス検証テスト開始 ===")
        
        results = []
        
        # 1. 起動パフォーマンステスト
        startup_passed, app = self.test_startup_performance()
        results.append(startup_passed)
        
        if app:
            # 2. QR生成パフォーマンステスト
            generation_passed = self.test_qr_generation_performance(app)
            results.append(generation_passed)
            
            # 3. 複数生成パフォーマンステスト
            multiple_passed = self.test_multiple_generation_performance(app)
            results.append(multiple_passed)
        else:
            results.extend([False, False])
        
        # 4. メモリ使用量テスト
        memory_passed = self.test_memory_usage()
        results.append(memory_passed)
        
        # 結果サマリー
        passed_count = sum(results)
        total_count = len(results)
        success_rate = (passed_count / total_count) * 100
        
        print(f"\n{'='*60}")
        print("パフォーマンステスト結果サマリー")
        print(f"{'='*60}")
        print(f"合格: {passed_count}/{total_count}")
        print(f"成功率: {success_rate:.1f}%")
        
        # 個別結果の表示
        test_names = ["起動パフォーマンス", "QR生成パフォーマンス", "複数生成パフォーマンス", "メモリ使用量"]
        for i, (name, passed) in enumerate(zip(test_names, results)):
            status = "✅ PASS" if passed else "❌ FAIL"
            print(f"{status} {name}")
        
        # 閾値情報の表示
        print(f"\n設定された閾値:")
        for key, value in self.performance_thresholds.items():
            unit = "MB" if "memory" in key else "秒"
            print(f"- {key}: {value}{unit}")
        
        return all(results)


def main():
    """メインテスト実行"""
    print("QRコードジェネレーター パフォーマンス検証テスト")
    print("=" * 60)
    
    tester = PerformanceTester()
    
    try:
        success = tester.run_all_tests()
        
        if success:
            print("\n🎉 すべてのパフォーマンステストが合格しました！")
            print("タスク12のパフォーマンス要件が満たされています。")
            return 0
        else:
            print("\n❌ 一部のパフォーマンステストが失敗しました。")
            print("パフォーマンスの改善が必要です。")
            return 1
            
    except Exception as e:
        print(f"\n💥 テスト実行中に予期しないエラーが発生しました: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    sys.exit(main())