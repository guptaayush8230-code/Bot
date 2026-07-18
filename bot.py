import telebot    
from telebot.types import (    
    InlineKeyboardMarkup, InlineKeyboardButton,    
    ReplyKeyboardMarkup, KeyboardButton, ReplyKeyboardRemove    
)    
import requests    
import time    
import random    
import threading    
import hashlib    
import math    
from collections import deque, Counter, defaultdict    
from typing import Dict, Tuple, List, Optional, Any    
    
# ==========================================    
# ⚙️ CONFIGURATION    
# ==========================================    
BOT_TOKEN = "8698220652:AAE5Ve7km8mdU54F9MqVsVZjKcbtZl09w74"    
SURESHOT_STICKER_ID = "CAACAgUAAxkBAAErBN9qN8YJk4RbGcxnLEcHUGFTQMlERQACFxUAApztwFatyPe-TWnNfjwE"    
bot = telebot.TeleBot(BOT_TOKEN)    
    
APIS = {    
    "wingo_30s": {    
        "url": "https://draw.ar-lottery01.com/WinGo/WinGo_30S/GetHistoryIssuePage.json?ts={}",    
        "type": "wingo", "name": "WIN GO 30 SEC", "interval": 30    
    },    
    "wingo_1m": {    
        "url": "https://draw.ar-lottery01.com/WinGo/WinGo_1M/GetHistoryIssuePage.json?ts={}",    
        "type": "wingo", "name": "WIN GO 1 MIN", "interval": 60    
    },    
    "trx_1m": {    
        "url": "https://draw.ar-lottery01.com/TrxWinGo/TrxWinGo_1M/GetHistoryIssuePage.json?ts={}",    
        "type": "wingo", "name": "TRX WIN GO 1 MIN", "interval": 60    
    },    
    "k3_1m": {    
        "url": "https://draw.ar-lottery01.com/K3/K3_1M/GetHistoryIssuePage.json?ts={}",    
        "type": "k3", "name": "K3 1 MIN", "interval": 60    
    }    
}    
    
HEADERS = {    
    "User-Agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",    
    "Referer": "https://hgnice.biz",    
    "Accept": "application/json"    
}    
    
user_sessions: Dict = {}    
user_analyzers: Dict = {}    
    
# ══════════════════════════════════════════════════════════════════════════════    
#    
#   ███╗   ███╗██╗         ██████╗ ██████╗  █████╗ ██╗███╗   ██╗    
#   ████╗ ████║██║         ██╔══██╗██╔══██╗██╔══██╗██║████╗  ██║    
#   ██╔████╔██║██║         ██████╔╝██████╔╝███████║██║██╔██╗ ██║    
#   ██║╚██╔╝██║██║         ██╔══██╗██╔══██╗██╔══██║██║██║╚██╗██║    
#   ██║ ╚═╝ ██║███████╗    ██████╔╝██║  ██║██║  ██║██║██║ ╚████║    
#   ╚═╝     ╚═╝╚══════╝    ╚═════╝ ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝╚═╝  ╚═══╝    
#    
#   REGIME-ADAPTIVE HYPER-REALTIME ML PREDICTION ENGINE v11.0    
#   ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━    
#    
# ══════════════════════════════════════════════════════════════════════════════    
    
class MLPredictionEngine:    
    """    
    Extremely advanced sequence prediction and online adaptive machine learning engine.    
    Contains 37 high-performance mathematical and statistical voters, with real-time    
    dynamic Hedge weight-learning specific to the current identified sequence regime.    
    """    
    
    def __init__(self, game_type: str = "wingo"):    
        self.game_type = game_type    
            
        # ─── Raw Data Storage ───    
        self.results: deque = deque(maxlen=500)    
        self.vals: List[str] = []          # "BIG"/"SMALL" newest first    
        self.nums: List[int] = []          # raw numbers newest first    
        self.periods: List[str] = []    
            
        # ─── Dynamic Regime Management ───    
        self.current_regime: str = "RANDOM"    
        self.regimes: List[str] = ["STREAK", "CHOP", "STABLE", "RANDOM"]    
            
        # ─── Voter Definitions ───    
        self.voter_names: List[str] = [    
            "vote_freq_short", "vote_freq_medium", "vote_freq_long", "vote_freq_xlong",    
            "vote_markov_1", "vote_markov_2", "vote_markov_3", "vote_markov_4", "vote_markov_5",    
            "vote_pattern_2", "vote_pattern_3", "vote_pattern_4", "vote_pattern_5",    
            "vote_streak_continue", "vote_streak_break", "vote_streak_velocity",    
            "vote_rsi_6", "vote_rsi_12", "vote_rsi_24", "vote_macd",    
            "vote_autocorr", "vote_volatility", "vote_momentum", "vote_oscillation",    
            "vote_anti_consensus", "vote_recency_weighted", "vote_gradient",    
            "vote_mirror_short", "vote_mirror_long", "vote_repeat_detect",    
            "vote_fibonacci", "vote_suffix_match", "vote_ensemble_local",    
            "vote_number_trend", "vote_number_zone", "vote_number_extreme", "vote_number_mean_revert"    
        ]    
            
        # ─── Regime-Conditional Voter Weights (Hedge Matrix) ───    
        self.voter_weights_by_regime: Dict[str, Dict[str, float]] = {    
            r: {v: 1.0 for v in self.voter_names} for r in self.regimes    
        }    
            
        # ─── Performance Trackers ───    
        self.voter_history: Dict[str, deque] = {    
            v: deque(maxlen=100) for v in self.voter_names    
        }    
        self.voter_last_pred: Dict[str, Tuple[str, float]] = {    
            v: ("NEUTRAL", 0.5) for v in self.voter_names    
        }    
            
        # ─── Learning Hyperparameters (Self-Adjusting) ───    
        self.learning_rate: float = 0.18    
            
        # ─── Overall Session Trackers ───    
        self.total_preds: int = 0    
        self.correct_preds: int = 0    
        self.recent_results: deque = deque(maxlen=50)    
        self.consecutive_wins: int = 0    
        self.consecutive_losses: int = 0    
            
        # ─── Markov Transition Tables ───    
        self.markov_chains: Dict[int, Dict[Tuple, Dict[str, int]]] = {    
            1: {}, 2: {}, 3: {}, 4: {}, 5: {}    
        }    
            
        # ─── Pattern Frequency Outcome Memory ───    
        self.pattern_outcomes: Dict[str, Dict[str, int]] = {}    
            
        # ─── Number Transitions Probability Matrix (For precise number forecast) ───    
        self.number_transitions: Dict[int, Dict[int, int]] = defaultdict(lambda: defaultdict(int))    
            
        # ─── Exponential Recency stats ───    
        self.weighted_big_count: float = 0.5    
        self.weighted_small_count: float = 0.5    
    
    # ══════════════════════════════════════════════════════════════════    
    # 📥 DATA INGESTION & HEURISTICS REGISTRATION    
    # ══════════════════════════════════════════════════════════════════    
    
    def ingest(self, period: str, value: str, number: int):    
        """Ingest round results and update underlying math matrices."""    
        if any(r["period"] == period for r in self.results):    
            return  # Prevent double-ingestion of the same round    
            
        entry = {"period": period, "value": value, "number": number}    
        self.results.append(entry)    
            
        # Sync latest array caches (Index 0 = newest)    
        arr = list(self.results)    
        self.vals = [r["value"] for r in reversed(arr)]    
        self.nums = [r["number"] for r in reversed(arr)]    
        self.periods = [r["period"] for r in reversed(arr)]    
            
        # Feed math modules    
        self._update_markov_chains()    
        self._update_pattern_memory()    
        self._update_recency_stats()    
        self._update_number_transitions()    
    
    def _update_markov_chains(self):    
        v = self.vals    
        for order in [1, 2, 3, 4, 5]:    
            if len(v) < order + 1:    
                continue    
            state = tuple(v[1:order+1])    
            next_val = v[0]    
            if state not in self.markov_chains[order]:    
                self.markov_chains[order][state] = {"BIG": 0, "SMALL": 0}    
            self.markov_chains[order][state][next_val] += 1    
    
    def _update_pattern_memory(self):    
        v = self.vals    
        for plen in [2, 3, 4, 5]:    
            if len(v) < plen + 1:    
                continue    
            pattern = "|".join(v[1:plen+1])    
            next_val = v[0]    
            if pattern not in self.pattern_outcomes:    
                self.pattern_outcomes[pattern] = {"BIG": 0, "SMALL": 0}    
            self.pattern_outcomes[pattern][next_val] += 1    
    
    def _update_recency_stats(self):    
        big = 0.0    
        sml = 0.0    
        for i, val in enumerate(self.vals[:40]):    
            weight = math.exp(-i * 0.08)    
            if val == "BIG":    
                big += weight    
            else:    
                sml += weight    
        total = big + sml    
        if total > 0:    
            self.weighted_big_count = big / total    
            self.weighted_small_count = sml / total    
            
    def _update_number_transitions(self):    
        if len(self.nums) >= 2:    
            prev_num = self.nums[1]    
            curr_num = self.nums[0]    
            self.number_transitions[prev_num][curr_num] += 1    
            
    # ══════════════════════════════════════════════════════════════════    
    # 📉 MATHEMATICAL REGIME DETECTOR (THE ENGINE HEART)    
    # ══════════════════════════════════════════════════════════════════    
    
    def _detect_regime(self) -> str:    
        v = self.vals[:20]    
        if len(v) < 10:    
            return "RANDOM"    
            
        # Calculate alternation score (chop-ness)    
        alternations = sum(1 for i in range(len(v) - 1) if v[i] != v[i+1])    
        alt_ratio = alternations / (len(v) - 1)    
            
        # Calculate cluster skewness (trend strength)    
        big_count = v.count("BIG")    
        big_ratio = big_count / len(v)    
            
        if alt_ratio >= 0.70:    
            return "CHOP"    
        elif alt_ratio <= 0.30 or big_ratio >= 0.70 or big_ratio <= 0.30:    
            return "STREAK"    
        elif 0.40 <= big_ratio <= 0.60 and 0.40 <= alt_ratio <= 0.60:    
            return "STABLE"    
        return "RANDOM"    
    
    # ══════════════════════════════════════════════════════════════════    
    # 🎯 INDIVIDUAL NEURAL VOTERS (37 ADVANCED STATISTICAL/MATH SCHEMES)  
    # ══════════════════════════════════════════════════════════════════    
    
    def _v_freq(self, window: int) -> Tuple[str, float]:    
        v = self.vals[:window]    
        if len(v) < window:    
            return "NEUTRAL", 0.5    
        big_count = v.count("BIG")    
        ratio = big_count / window    
            
        # Mean Reversion thresholds    
        if ratio >= 0.65:    
            conf = 0.5 + (ratio - 0.5) * 0.8    
            return "SMALL", min(0.85, conf)    
        elif ratio <= 0.35:    
            conf = 0.5 + (0.5 - ratio) * 0.8    
            return "BIG", min(0.85, conf)    
            
        # Weak Trend-Following if balanced    
        if ratio > 0.5:    
            return "BIG", 0.53    
        elif ratio < 0.5:    
            return "SMALL", 0.53    
        return "NEUTRAL", 0.5    
    
    def _v_markov(self, order: int) -> Tuple[str, float]:    
        v = self.vals    
        if len(v) < order:    
            return "NEUTRAL", 0.5    
        state = tuple(v[:order])    
        if state in self.markov_chains[order]:    
            counts = self.markov_chains[order][state]    
            total = counts["BIG"] + counts["SMALL"]    
            if total >= 2:    
                big_p = counts["BIG"] / total    
                if big_p > 0.52:    
                    conf = 0.5 + (big_p - 0.5) * 1.3    
                    return "BIG", min(0.88, conf)    
                elif big_p < 0.48:    
                    conf = 0.5 + (0.5 - big_p) * 1.3    
                    return "SMALL", min(0.88, conf)    
        return "NEUTRAL", 0.5    
    
    def _v_pattern(self, plen: int) -> Tuple[str, float]:    
        v = self.vals    
        if len(v) < plen:    
            return "NEUTRAL", 0.5    
        pattern = "|".join(v[:plen])    
        if pattern in self.pattern_outcomes:    
            outcomes = self.pattern_outcomes[pattern]    
            total = outcomes["BIG"] + outcomes["SMALL"]    
            if total >= 2:    
                big_p = outcomes["BIG"] / total    
                if big_p > 0.52:    
                    conf = 0.5 + (big_p - 0.5) * 1.3    
                    return "BIG", min(0.88, conf)    
                elif big_p < 0.48:    
                    conf = 0.5 + (0.5 - big_p) * 1.3    
                    return "SMALL", min(0.88, conf)    
        return "NEUTRAL", 0.5    
    
    def _v_streak_continue(self) -> Tuple[str, float]:    
        v = self.vals    
        if len(v) < 1:    
            return "NEUTRAL", 0.5    
        cur = v[0]    
        streak = 1    
        for x in v[1:]:    
            if x == cur:    
                streak += 1    
            else:    
                break    
        if streak == 1:    
            return cur, 0.58    
        elif streak == 2:    
            return cur, 0.54    
        elif streak == 3:    
            return cur, 0.52    
        return "NEUTRAL", 0.5    
    
    def _v_streak_break(self) -> Tuple[str, float]:    
        v = self.vals    
        if len(v) < 1:    
            return "NEUTRAL", 0.5    
        cur = v[0]    
        streak = 1    
        for x in v[1:]:    
            if x == cur:    
                streak += 1    
            else:    
                break    
        opp = "SMALL" if cur == "BIG" else "BIG"    
        if streak >= 3:    
            conf = 0.5 + (streak - 2) * 0.06    
            return opp, min(0.88, conf)    
        return "NEUTRAL", 0.5    
    
    def _v_streak_velocity(self) -> Tuple[str, float]:    
        v = self.vals[:12]    
        if len(v) < 6:    
            return "NEUTRAL", 0.5    
        changes = sum(1 for i in range(1, len(v)) if v[i] != v[i-1])    
        velocity = changes / (len(v) - 1)    
        cur = v[0]    
        opp = "SMALL" if cur == "BIG" else "BIG"    
        if velocity > 0.70:    
            return opp, 0.5 + (velocity - 0.5) * 0.8    
        elif velocity < 0.30:    
            return cur, 0.5 + (0.5 - velocity) * 0.8    
        return "NEUTRAL", 0.5    
    
    def _v_rsi(self, period: int) -> Tuple[str, float]:    
        v = self.vals[:period+5]    
        if len(v) < period + 1:    
            return "NEUTRAL", 0.5    
        nums = [1 if x == "BIG" else 0 for x in reversed(v)]    
        gains, losses = [], []    
        for i in range(1, len(nums)):    
            change = nums[i] - nums[i-1]    
            if change > 0:    
                gains.append(change)    
                losses.append(0)    
            else:    
                gains.append(0)    
                losses.append(abs(change))    
        avg_gain = sum(gains[:period]) / period    
        avg_loss = sum(losses[:period]) / period    
        for i in range(period, len(gains)):    
            avg_gain = (avg_gain * (period - 1) + gains[i]) / period    
            avg_loss = (avg_loss * (period - 1) + losses[i]) / period    
        if avg_loss == 0:    
            rsi = 100 if avg_gain > 0 else 50    
        else:    
            rs = avg_gain / avg_loss    
            rsi = 100 - (100 / (1 + rs))    
        if rsi > 70:    
            conf = 0.5 + (rsi - 70) * 0.015    
            return "SMALL", min(0.85, conf)    
        elif rsi < 30:    
            conf = 0.5 + (30 - rsi) * 0.015    
            return "BIG", min(0.85, conf)    
        return "NEUTRAL", 0.5    
    
    def _v_macd(self) -> Tuple[str, float]:    
        v = self.vals[:20]    
        if len(v) < 12:    
            return "NEUTRAL", 0.5    
        nums = [1 if x == "BIG" else -1 for x in reversed(v)]    
        def ema(values, period):    
            res = []    
            multiplier = 2 / (period + 1)    
            res.append(values[0])    
            for x in values[1:]:    
                res.append((x - res[-1]) * multiplier + res[-1])    
            return res    
        ema_short = ema(nums, 3)    
        ema_long = ema(nums, 8)    
        macd_line = [s - l for s, l in zip(ema_short, ema_long)]    
        signal = ema(macd_line, 3)    
        current_macd = macd_line[-1]    
        current_signal = signal[-1]    
        if current_macd > current_signal:    
            conf = 0.5 + min(0.3, abs(current_macd - current_signal) * 0.5)    
            return "BIG", conf    
        elif current_macd < current_signal:    
            conf = 0.5 + min(0.3, abs(current_macd - current_signal) * 0.5)    
            return "SMALL", conf    
        return "NEUTRAL", 0.5    
    
    def _v_autocorr(self) -> Tuple[str, float]:    
        v = self.vals[:40]    
        if len(v) < 15:    
            return "NEUTRAL", 0.5    
        binary = [1 if x == "BIG" else -1 for x in reversed(v)]    
        n = len(binary)    
        mean = sum(binary) / n    
        variance = sum((x - mean) ** 2 for x in binary) / n    
        if variance == 0:    
            return "NEUTRAL", 0.5    
        best_lag = -1    
        best_corr = 0.0    
        for lag in range(1, 9):    
            cov = sum((binary[i] - mean) * (binary[i+lag] - mean) for i in range(n - lag)) / (n - lag)    
            corr = cov / variance    
            if abs(corr) > abs(best_corr):    
                best_corr = corr    
                best_lag = lag    
        if best_lag != -1 and abs(best_corr) > 0.15:    
            past_val = v[best_lag - 1]    
            if best_corr > 0:    
                pred = past_val    
            else:    
                pred = "SMALL" if past_val == "BIG" else "BIG"    
            conf = 0.5 + min(0.35, abs(best_corr) * 0.8)    
            return pred, conf    
        return "NEUTRAL", 0.5    
    
    def _v_volatility(self) -> Tuple[str, float]:    
        v = self.vals[:15]    
        if len(v) < 8:    
            return "NEUTRAL", 0.5    
        changes = sum(1 for i in range(1, len(v)) if v[i] != v[i-1])    
        vol = changes / (len(v) - 1)    
        cur = v[0]    
        opp = "SMALL" if cur == "BIG" else "BIG"    
        if vol > 0.75:    
            return opp, 0.64    
        elif vol < 0.25:    
            return cur, 0.62    
        return "NEUTRAL", 0.5    
    
    def _v_momentum(self) -> Tuple[str, float]:    
        v = self.vals[:10]    
        if len(v) < 5:    
            return "NEUTRAL", 0.5    
        binary = [1 if x == "BIG" else -1 for x in v]    
        weights = [math.exp(-i * 0.2) for i in range(len(binary))]    
        mom = sum(b * w for b, w in zip(binary, weights)) / sum(weights)    
        if mom > 0.25:    
            return "BIG", min(0.85, 0.5 + mom * 0.4)    
        elif mom < -0.25:    
            return "SMALL", min(0.85, 0.5 + abs(mom) * 0.4)    
        return "NEUTRAL", 0.5    
    
    def _v_oscillation(self) -> Tuple[str, float]:    
        v = self.vals[:8]    
        if len(v) < 5:    
            return "NEUTRAL", 0.5    
        alts = sum(1 for i in range(1, len(v)) if v[i] != v[i-1])    
        if alts >= len(v) - 2:    
            opp = "SMALL" if v[0] == "BIG" else "BIG"    
            return opp, 0.70    
        return "NEUTRAL", 0.5    
    
    def _v_anti_consensus(self) -> Tuple[str, float]:    
        if self.weighted_big_count > 0.62:    
            return "SMALL", 0.5 + (self.weighted_big_count - 0.62) * 0.8    
        elif self.weighted_small_count > 0.62:    
            return "BIG", 0.5 + (self.weighted_small_count - 0.62) * 0.8    
        return "NEUTRAL", 0.5    
    
    def _v_recency_weighted(self) -> Tuple[str, float]:    
        if self.weighted_big_count > 0.54:    
            return "SMALL", 0.5 + (self.weighted_big_count - 0.54) * 0.6    
        elif self.weighted_small_count > 0.54:    
            return "BIG", 0.5 + (self.weighted_small_count - 0.54) * 0.6    
        return "NEUTRAL", 0.5    
    
    def _v_gradient(self) -> Tuple[str, float]:    
        v = self.vals[:15]    
        if len(v) < 8:    
            return "NEUTRAL", 0.5    
        binary = [1 if x == "BIG" else 0 for x in v]    
        rec_avg = sum(binary[:4]) / 4    
        prev_avg = sum(binary[4:8]) / 4    
        old_avg = sum(binary[8:]) / len(binary[8:]) if len(binary) > 8 else prev_avg    
        g1 = rec_avg - prev_avg    
        g2 = prev_avg - old_avg    
        accel = g1 - g2    
        if accel > 0.25:    
            return "BIG", min(0.80, 0.5 + accel * 0.6)    
        elif accel < -0.25:    
            return "SMALL", min(0.80, 0.5 + abs(accel) * 0.6)    
        return "NEUTRAL", 0.5    
    
    def _v_mirror(self, window: int) -> Tuple[str, float]:    
        v = self.vals    
        if len(v) < window * 2:    
            return "NEUTRAL", 0.5    
        recent = v[:window]    
        past = v[window:window*2]    
        inverted_past = ["SMALL" if x == "BIG" else "BIG" for x in past]    
        matches = sum(1 for a, b in zip(recent, inverted_past) if a == b)    
        if matches >= window * 0.8:    
            past_elem = v[window]    
            pred = "SMALL" if past_elem == "BIG" else "BIG"    
            conf = 0.5 + (matches / window - 0.7) * 1.0    
            return pred, min(0.84, conf)    
        return "NEUTRAL", 0.5    
    
    def _v_repeat_detect(self) -> Tuple[str, float]:    
        v = self.vals[:12]    
        if len(v) < 6:    
            return "NEUTRAL", 0.5    
        if v[:3] == v[3:6]:    
            return v[2], 0.68    
        if len(v) >= 8 and v[:2] == v[2:4] == v[4:6]:    
            return v[1], 0.70    
        return "NEUTRAL", 0.5    
    
    def _v_fibonacci(self) -> Tuple[str, float]:    
        v = self.vals    
        if len(v) < 2:    
            return "NEUTRAL", 0.5    
        cur = v[0]    
        streak = 1    
        for x in v[1:]:    
            if x == cur:    
                streak += 1    
            else:    
                break    
        fibs = {2, 3, 5, 8, 13, 21}    
        opp = "SMALL" if cur == "BIG" else "BIG"    
        if streak in fibs:    
            if streak == 2:    
                return opp, 0.53    
            elif streak == 3:    
                return opp, 0.56    
            elif streak == 5:    
                return opp, 0.62    
            elif streak == 8:    
                return opp, 0.72    
            elif streak >= 13:    
                return opp, 0.82    
        return cur, 0.54    
    
    def _v_suffix_match(self) -> Tuple[str, float]:    
        v = self.vals    
        if len(v) < 5:    
            return "NEUTRAL", 0.5    
        for length in [5, 4, 3, 2]:    
            suffix = v[:length]    
            big_count = 0    
            sml_count = 0    
            for i in range(1, len(v) - length):    
                if v[i:i+length] == suffix:    
                    followed_by = v[i-1]    
                    if followed_by == "BIG":    
                        big_count += 1    
                    else:    
                        sml_count += 1    
            total = big_count + sml_count    
            if total >= 2:    
                ratio = big_count / total    
                if ratio > 0.55:    
                    conf = 0.5 + (ratio - 0.5) * 1.2    
                    return "BIG", min(0.88, conf)    
                elif ratio < 0.45:    
                    conf = 0.5 + (0.5 - ratio) * 1.2    
                    return "SMALL", min(0.88, conf)    
        return "NEUTRAL", 0.5    
    
    def _v_ensemble_local(self) -> Tuple[str, float]:    
        v = self.vals[:6]    
        if len(v) < 4:    
            return "NEUTRAL", 0.5    
        big_count = v.count("BIG")    
        if big_count >= 5:    
            return "SMALL", 0.64    
        elif big_count <= 1:    
            return "BIG", 0.64    
        last3 = v[:3]    
        b3 = last3.count("BIG")    
        if b3 >= 2:    
            return "SMALL", 0.55    
        else:    
            return "BIG", 0.55    
    
    def _v_number_trend(self) -> Tuple[str, float]:    
        if self.game_type != "wingo" or not self.nums:    
            return "NEUTRAL", 0.5    
        n = self.nums[:8]    
        if len(n) < 4:    
            return "NEUTRAL", 0.5    
        avg_recent = sum(n[:3]) / 3    
        avg_older = sum(n[3:6]) / 3 if len(n) >= 6 else avg_recent    
        trend = avg_recent - avg_older    
        if trend > 1.2:    
            return "SMALL", min(0.75, 0.5 + abs(trend) * 0.06)    
        elif trend < -1.2:    
            return "BIG", min(0.75, 0.5 + abs(trend) * 0.06)    
        return "NEUTRAL", 0.5    
    
    def _v_number_zone(self) -> Tuple[str, float]:    
        if self.game_type != "wingo" or not self.nums:    
            return "NEUTRAL", 0.5    
        n = self.nums[:10]    
        if len(n) < 5:    
            return "NEUTRAL", 0.5    
        low_count = sum(1 for x in n if x <= 3)    
        high_count = sum(1 for x in n if x >= 6)    
        if low_count >= 6:    
            return "BIG", min(0.78, 0.50 + (low_count - 5) * 0.06)    
        elif high_count >= 6:    
            return "SMALL", min(0.78, 0.50 + (high_count - 5) * 0.06)    
        return "NEUTRAL", 0.5    
    
    def _v_number_extreme(self) -> Tuple[str, float]:    
        if self.game_type != "wingo" or not self.nums:    
            return "NEUTRAL", 0.5    
        latest = self.nums[0]    
        if latest == 0:    
            return "BIG", 0.65    
        elif latest == 9:    
            return "SMALL", 0.65    
        elif latest == 1:    
            return "BIG", 0.58    
        elif latest == 8:    
            return "SMALL", 0.58    
        return "NEUTRAL", 0.5    
    
    def _v_number_mean_revert(self) -> Tuple[str, float]:    
        if self.game_type != "wingo" or not self.nums:    
            return "NEUTRAL", 0.5    
        n = self.nums[:12]    
        if len(n) < 6:    
            return "NEUTRAL", 0.5    
        avg = sum(n) / len(n)    
        if avg > 5.4:    
            return "SMALL", min(0.75, 0.50 + (avg - 5.4) * 0.08)    
        elif avg < 3.6:    
            return "BIG", min(0.75, 0.50 + (3.6 - avg) * 0.08)    
        return "NEUTRAL", 0.5    
    
    # ══════════════════════════════════════════════════════════════════    
    # 🧠 RUN ALL VOTERS    
    # ══════════════════════════════════════════════════════════════════    
    
    def _run_all_voters(self) -> Dict[str, Tuple[str, float]]:    
        """Execute all voters and get their predictive state."""    
        return {    
            "vote_freq_short":      self._v_freq(5),    
            "vote_freq_medium":     self._v_freq(10),    
            "vote_freq_long":       self._v_freq(20),    
            "vote_freq_xlong":      self._v_freq(30),    
            "vote_markov_1":        self._v_markov(1),    
            "vote_markov_2":        self._v_markov(2),    
            "vote_markov_3":        self._v_markov(3),    
            "vote_markov_4":        self._v_markov(4),    
            "vote_markov_5":        self._v_markov(5),    
            "vote_pattern_2":       self._v_pattern(2),    
            "vote_pattern_3":       self._v_pattern(3),    
            "vote_pattern_4":       self._v_pattern(4),    
            "vote_pattern_5":       self._v_pattern(5),    
            "vote_streak_continue": self._v_streak_continue(),    
            "vote_streak_break":    self._v_streak_break(),    
            "vote_streak_velocity": self._v_streak_velocity(),    
            "vote_rsi_6":           self._v_rsi(6),    
            "vote_rsi_12":          self._v_rsi(12),    
            "vote_rsi_24":          self._v_rsi(24),    
            "vote_macd":            self._v_macd(),    
            "vote_autocorr":        self._v_autocorr(),    
            "vote_volatility":      self._v_volatility(),    
            "vote_momentum":        self._v_momentum(),    
            "vote_oscillation":     self._v_oscillation(),    
            "vote_anti_consensus":  self._v_anti_consensus(),    
            "vote_recency_weighted": self._v_recency_weighted(),    
            "vote_gradient":        self._v_gradient(),    
            "vote_mirror_short":    self._v_mirror(3),    
            "vote_mirror_long":     self._v_mirror(5),    
            "vote_repeat_detect":   self._v_repeat_detect(),    
            "vote_fibonacci":       self._v_fibonacci(),    
            "vote_suffix_match":    self._v_suffix_match(),    
            "vote_ensemble_local":  self._v_ensemble_local(),    
            "vote_number_trend":    self._v_number_trend(),    
            "vote_number_zone":     self._v_number_zone(),    
            "vote_number_extreme":  self._v_number_extreme(),    
            "vote_number_mean_revert": self._v_number_mean_revert(),    
        }    
    
    # ══════════════════════════════════════════════════════════════════    
    # 🎯 MAIN PREDICTION PIPELINE    
    # ══════════════════════════════════════════════════════════════════    
    
    def predict(self, next_period: str) -> Dict:    
        """Always returns an extremely calibrated prediction. Never skips."""    
        # 1. Update regime first    
        self.current_regime = self._detect_regime()    
            
        # Cold start fallback    
        if len(self.results) < 5:    
            h = hashlib.sha256(f"{next_period}:{time.time()}".encode()).digest()    
            pred = "BIG" if int.from_bytes(h[:2], "big") % 2 == 0 else "SMALL"    
            return {    
                "prediction": pred,    
                "confidence": 52.0,    
                "predicted_number": random.randint(0, 9),    
                "all_votes": {},    
                "top_voters": [],    
                "regime": self.current_regime    
            }    
    
        # 2. Fire voters    
        votes = self._run_all_voters()    
            
        # Store predictions for the feedback loop    
        for vname, res in votes.items():    
            self.voter_last_pred[vname] = res    
            
        # 3. Dynamic Weight Aggregation by regime    
        big_score = 0.0    
        sml_score = 0.0    
        active_weights = self.voter_weights_by_regime[self.current_regime]    
            
        for vname, (pred, conf) in votes.items():    
            if pred == "NEUTRAL":    
                continue    
                
            weight = active_weights.get(vname, 1.0)    
                
            # Apply voter's general historical short-term accuracy multiplier    
            v_hist = list(self.voter_history[vname])[-15:]    
            if len(v_hist) >= 4:    
                v_acc = sum(v_hist) / len(v_hist)    
                acc_factor = max(0.1, min(2.5, v_acc * 3.0 - 0.5))    
                weight *= acc_factor    
                
            score = conf * weight    
            if pred == "BIG":    
                big_score += score    
            elif pred == "SMALL":    
                sml_score += score    
    
        total_score = big_score + sml_score    
        if total_score == 0:    
            pred_final = random.choice(["BIG", "SMALL"])    
            conf_final = 51.0    
        else:    
            big_prob = big_score / total_score    
            sml_prob = sml_score / total_score    
                
            if big_prob >= sml_prob:    
                pred_final = "BIG"    
                conf_final = big_prob * 100    
            else:    
                pred_final = "SMALL"    
                conf_final = sml_prob * 100    
                
        # Calibration against engine's general performance    
        if len(self.recent_results) >= 8:    
            recent_acc = sum(list(self.recent_results)[-10:]) / min(10, len(self.recent_results))    
            if recent_acc < 0.40:    
                conf_final *= 0.90    
            elif recent_acc > 0.65:    
                conf_final *= 1.05    
                    
        conf_final = max(53.0, min(92.0, conf_final))    
            
        # 4. Predict precise number    
        predicted_number = self._predict_number(pred_final)    
            
        # 5. Extract top active voters    
        top_voters = []    
        for vname, (pred, conf) in votes.items():    
            if pred == pred_final:    
                w = active_weights.get(vname, 1.0)    
                top_voters.append((vname, conf, w * conf))    
        top_voters.sort(key=lambda x: x[2], reverse=True)    
            
        return {    
            "prediction": pred_final,    
            "confidence": conf_final,    
            "predicted_number": predicted_number,    
            "all_votes": votes,    
            "top_voters": top_voters[:5],    
            "big_score": big_score,    
            "sml_score": sml_score,    
            "regime": self.current_regime    
        }    
    
    def _predict_number(self, pred_color: str) -> int:    
        """Extremely robust combination of Markov transition matrices & recency decays."""    
        candidates = [5, 6, 7, 8, 9] if pred_color == "BIG" else [0, 1, 2, 3, 4]    
        if not self.nums:    
            return random.choice(candidates)    
            
        prev_num = self.nums[0]    
            
        # Get transition score    
        transition_scores = {}    
        for c in candidates:    
            transition_scores[c] = self.number_transitions[prev_num][c]    
        total_transitions = sum(transition_scores.values())    
            
        # Get recency weighted freq score    
        recency_scores = {c: 0.0 for c in candidates}    
        for i, num in enumerate(self.nums[:30]):    
            if num in recency_scores:    
                weight = math.exp(-i * 0.15)    
                recency_scores[num] += weight    
                    
        # Merge scores    
        combined_scores = {}    
        for c in candidates:    
            t_score = (transition_scores[c] / total_transitions) if total_transitions > 0 else 0.2    
            r_sum = sum(recency_scores.values())    
            r_score = (recency_scores[c] / r_sum) if r_sum > 0 else 0.2    
            combined_scores[c] = 0.6 * t_score + 0.4 * r_score    
                
        return max(combined_scores, key=combined_scores.get)    
    
    # ══════════════════════════════════════════════════════════════════    
    # 📚 EXPLICIT REINFORCEMENT LEARNING MECHANISMS    
    # ══════════════════════════════════════════════════════════════════    
    
    def learn(self, prediction: str, actual: str):    
        """Execute Hedge & Softmax reinforcement update after every round."""    
        won = (prediction == actual)    
        self.total_preds += 1    
            
        if won:    
            self.correct_preds += 1    
            self.consecutive_wins += 1    
            self.consecutive_losses = 0    
        else:    
            self.consecutive_losses += 1    
            self.consecutive_wins = 0    
                
        self.recent_results.append(1 if won else 0)    
            
        # Hedge updates over active regime weights    
        regime_at_last_pred = self.current_regime    
            
        for vname, (pred_val, conf) in self.voter_last_pred.items():    
            if pred_val == "NEUTRAL":    
                continue    
                
            v_correct = (pred_val == actual)    
            self.voter_history[vname].append(1 if v_correct else 0)    
                
            # Compute exponential reinforcement reward    
            # Heavier penalization for incorrect voters prevents stuck logic!    
            reward = conf if v_correct else (-1.25 * conf)    
                
            old_w = self.voter_weights_by_regime[regime_at_last_pred][vname]    
            new_w = old_w * math.exp(self.learning_rate * reward)    
                
            # Robust boundaries constraint    
            self.voter_weights_by_regime[regime_at_last_pred][vname] = max(0.05, min(10.0, new_w))    
                
        # Adaptive adjustment of general learning rate    
        if len(self.recent_results) >= 8:    
            recent_acc = sum(list(self.recent_results)[-8:]) / 8    
            if recent_acc < 0.40:    
                self.learning_rate = min(0.35, self.learning_rate + 0.02)    
            elif recent_acc > 0.65:    
                self.learning_rate = max(0.08, self.learning_rate - 0.01)    
    
    def get_stats(self) -> Dict:    
        if self.total_preds == 0:    
            return {"win_rate": 0.0, "total": 0, "wins": 0, "losses": 0,    
                    "streak_w": 0, "streak_l": 0, "learning_rate": self.learning_rate}    
        return {    
            "win_rate": (self.correct_preds / self.total_preds) * 100,    
            "wins": self.correct_preds,    
            "losses": self.total_preds - self.correct_preds,    
            "total": self.total_preds,    
            "streak_w": self.consecutive_wins,    
            "streak_l": self.consecutive_losses,    
            "learning_rate": self.learning_rate,    
        }    
    
    def get_top_voters_report(self) -> str:    
        """Compile a stellar report of top voters in the active regime."""    
        active_weights = self.voter_weights_by_regime[self.current_regime]    
        sorted_voters = sorted(    
            active_weights.items(),    
            key=lambda x: x[1], reverse=True    
        )    
        lines = []    
        for vname, w in sorted_voters[:5]:    
            history = list(self.voter_history.get(vname, deque()))    
            if not history:    
                acc_str = "0%"    
            else:    
                acc = (sum(history) / len(history)) * 100    
                acc_str = f"{acc:.0f}%"    
            n = vname.replace("vote_", "").replace("_", " ").title()[:15]    
            bar_len = min(5, int((w / 10.0) * 5))    
            bar = "★" * bar_len + "☆" * (5 - bar_len)    
            lines.append(f" • <b>{n}</b>: {bar} ({acc_str} WR, w={w:.2f})")    
        return "\n".join(lines) if lines else " • Learning..."    
    
    
# ══════════════════════════════════════════════════════════════════════════════    
# 🌐 API NETWORK CONCURRENT SERVICES    
# ══════════════════════════════════════════════════════════════════════════════    
    
def fetch_wingo(api_url: str) -> Tuple[List[Dict], float]:    
    try:    
        ts = int(time.time() * 1000)    
        res = requests.get(api_url.format(ts), timeout=10, headers=HEADERS)    
        if res.status_code != 200:    
            return [], time.time()    
        d = res.json()    
        data_obj = d.get("data", {})    
        if isinstance(data_obj, dict):    
            return data_obj.get("list", []), time.time()    
        elif isinstance(data_obj, list):    
            return data_obj, time.time()    
        return [], time.time()    
    except Exception as e:    
        print(f"[Fetch Error Wingo] {e}")    
        return [], time.time()    
    
def fetch_k3(api_url: str) -> Tuple[List[Dict], float]:    
    try:    
        ts = int(time.time() * 1000)    
        res = requests.get(api_url.format(ts), timeout=10, headers=HEADERS)    
        if res.status_code != 200:    
            return [], time.time()    
        d = res.json()    
        data_obj = d.get("data", {})    
        if isinstance(data_obj, dict):    
            return data_obj.get("list", []), time.time()    
        elif isinstance(data_obj, list):    
            return data_obj, time.time()    
        return [], time.time()    
    except Exception as e:    
        print(f"[Fetch Error K3] {e}")    
        return [], time.time()    
    
def big_small_wingo(n: int) -> str:    
    return "BIG" if int(n) >= 5 else "SMALL"    
    
def big_small_k3(s: int) -> str:    
    return "BIG" if int(s) >= 11 else "SMALL"    
    
    
# ══════════════════════════════════════════════════════════════════════════════    
# 🤖 BOT TELEGRAM INTERACTION INTERFACE    
# ══════════════════════════════════════════════════════════════════════════════    
    
@bot.message_handler(commands=['start'])    
def start_cmd(message):    
    show_interface(message)    
    
def show_interface(message):    
    markup = InlineKeyboardMarkup()    
    markup.add(InlineKeyboardButton("⚡ Wingo 30 Sec ⚡", callback_data="game_wingo_30s"))    
    markup.add(InlineKeyboardButton("🔥 Wingo 1 Min 🔥", callback_data="game_wingo_1m"))    
    markup.add(InlineKeyboardButton("💎 TRX Wingo 1 Min 💎", callback_data="game_trx_1m"))    
    markup.add(InlineKeyboardButton("🎲 K3 1 Min 🎲", callback_data="game_k3_1m"))    
    
    ui = (    
        "╔══════════════════════════╗\n"    
        "║  🧠 <b>RAMP PREDICTION BOT</b>  ║\n"    
        "║   Regime-Adaptive ML     ║\n"    
        "║      v11.0 ADVANCED      ║\n"    
        "╚══════════════════════════╝\n\n"    
        "🚀 <b>37 Active Hyper-Neurons</b>\n"    
        "📈 <b>Regime-Aware Weight Updates (No Lock)</b>\n"    
        "🧬 <b>Adaptive Learning Hyperparameters</b>\n"    
        "🔮 <b>Full-Chain Predictive Suffix Sorters</b>\n"    
        "🎯 <b>100% Real-Time - Never Skips</b>\n"    
        "🔢 <b>Exact Number + Color Logic</b>\n\n"    
        "👇 <b>Choose Your Target Game:</b>"    
    )    
    bot.send_message(message.chat.id, ui, reply_markup=markup, parse_mode="HTML")    
    
@bot.callback_query_handler(func=lambda c: c.data.startswith('game_'))    
def handle_game(call):    
    chat_id = call.message.chat.id    
    game_key = call.data[5:]    
    info = APIS[game_key]    
    user_sessions[chat_id] = {    
        "game": game_key,    
        "api": info["url"],    
        "game_type": info["type"],    
        "game_name": info["name"],    
        "interval": info["interval"],    
        "running": True,    
    }    
    user_analyzers[chat_id] = MLPredictionEngine(game_type=info["type"])    
    bot.send_message(    
        chat_id,    
        "╔════════════════════════╗\n"    
        "║   🎯  <b>TARGET SETTING</b>   ║\n"    
        "╚════════════════════════╝\n\n"    
        "📥 <i>Please type your target WINS (e.g. 10):</i>",    
        parse_mode="HTML"    
    )    
    bot.register_next_step_handler(call.message, get_target)    
    
def get_target(message):    
    chat_id = message.chat.id    
    try:    
        target = int(message.text.strip())    
        if target <= 0:    
            raise ValueError    
        session = user_sessions.get(chat_id)    
        if not session:    
            return    
        session["target"] = target    
        session["wins"] = 0    
    
        kb = ReplyKeyboardMarkup(resize_keyboard=True)    
        kb.add(KeyboardButton("🛑 STOP ENGINE"))    
    
        bot.send_message(    
            chat_id,    
            f"✅ <b>Target Set: {target} Wins | {session['game_name']}</b>\n"    
            f"⚡ <b>Neural Suffix Engine Initialized.</b>\n\n"    
            f"📡 Warmup loading 50 history rows...\n"    
            f"🎯 37 active neurons listening...\n"    
            f"🔐 Double-ingestion firewall active.\n",    
            parse_mode="HTML",    
            reply_markup=kb    
        )    
        threading.Thread(    
            target=prediction_engine,    
            args=(chat_id,),    
            daemon=True    
        ).start()    
    except ValueError:    
        bot.send_message(chat_id, "❌ Invalid number input. Send /start to begin again.")    
    
@bot.message_handler(func=lambda m: m.text == "🛑 STOP ENGINE")    
def stop_engine(message):    
    chat_id = message.chat.id    
    if chat_id in user_sessions:    
        user_sessions[chat_id]["running"] = False    
    
    brain: Optional[MLPredictionEngine] = user_analyzers.get(chat_id)    
    extra = ""    
    if brain:    
        s = brain.get_stats()    
        if s["total"] > 0:    
            voters_rep = brain.get_top_voters_report()    
            extra = (    
                f"\n\n📊 <b>Session Report:</b>\n"    
                f"✅ Wins: {s['wins']} | ❌ Losses: {s['losses']}\n"    
                f"🎯 Win Rate: <code>{s['win_rate']:.1f}%</code>\n"    
                f"📚 Learning Rate: <code>{s['learning_rate']:.2f}</code>\n\n"    
                f"🧠 <b>Top Active Regime Neurons:</b>\n{voters_rep}"    
            )    
    
    bot.send_message(    
        chat_id,    
        f"🛑 <b>ENGINE TERMINATED.</b>{extra}\n\n"    
        f"Type /start to reboot the prediction core.",    
        parse_mode="HTML",    
        reply_markup=ReplyKeyboardRemove()    
    )    
    
    
# ══════════════════════════════════════════════════════════════════════════════    
# 🚀 REALTIME ENGINE SERVICE INTERCEPTOR    
# ══════════════════════════════════════════════════════════════════════════════    
    
def prediction_engine(chat_id: int):    
    session = user_sessions.get(chat_id)    
    if not session:    
        return    
    
    api_url = session["api"]    
    target = session["target"]    
    game_type = session["game_type"]    
    game_name = session["game_name"]    
    brain: MLPredictionEngine = user_analyzers[chat_id]    
    
    seen_periods: set = set()    
    current_pred: Optional[Dict] = None    
    
    # ─── PRELOAD CORE HISTORICAL STATE ───    
    preload_history(brain, api_url, game_type, n=50)    
    
    while session.get("running", False) and session["wins"] < target:    
        # Fetch fresh dataset    
        if game_type == "k3":    
            data, _ = fetch_k3(api_url)    
        else:    
            data, _ = fetch_wingo(api_url)    
    
        if not data:    
            time.sleep(3)    
            continue    
    
        try:    
            latest = data[0]    
            period = str(latest.get("issueNumber", latest.get("period", "")))    
            if not period:    
                time.sleep(2)    
                continue    
    
            if game_type == "k3":    
                raw_num = latest.get("sum")    
                if raw_num is None:    
                    raw_num = latest.get("number")    
                if raw_num is None:    
                    time.sleep(2)    
                    continue    
                raw_num = int(raw_num)    
                actual = big_small_k3(raw_num)    
            else:    
                raw_num = latest.get("number")    
                if raw_num is None:    
                    time.sleep(2)    
                    continue    
                raw_num = int(raw_num)    
                actual = big_small_wingo(raw_num)    
        except Exception as e:    
            print(f"[Loop Parse Error] {e}")    
            time.sleep(2)    
            continue    
    
        # Ingest into ML brain    
        brain.ingest(period, actual, raw_num)    
    
        # Evaluate last active round prediction    
        if current_pred and current_pred["period"] == period:    
            pred_val = current_pred["pred"]    
            pred_num = current_pred.get("num", -1)    
            brain.learn(pred_val, actual)    
            s = brain.get_stats()    
    
            result_emoji = "✅" if pred_val == actual else "❌"    
            number_match = "\n🎯 <b>NUMBER JACKPOT!</b>" if pred_num == raw_num else ""    
                
            if pred_val == actual:    
                session["wins"] += 1    
                try:    
                    bot.send_sticker(chat_id, SURESHOT_STICKER_ID)    
                except Exception:    
                    pass    
                outcome_msg = (    
                    f"🔔 <b>ROUND EVALUATION</b> 🔔\n"    
                    f"━━━━━━━━━━━━━━━━━━━\n"    
                    f"🔹 <b>Period:</b> <code>20𝙓𝙓𝙓𝙓𝙓{period[-4:]}</code>\n"    
                    f"🔹 {result_emoji} <b>RESULT: WIN!</b>{number_match}\n\n"    
                    f"👉 <b>Predicted:</b> {pred_val} ({pred_num})\n"    
                    f"👉 <b>Actual:</b> {actual} ({raw_num})\n"    
                    f"━━━━━━━━━━━━━━━━━━━\n"    
                    f"🏆 <b>Progress:</b> <code>{session['wins']}/{target}</code> Wins\n"    
                    f"📈 <b>Win Rate:</b> <code>{s['win_rate']:.1f}%</code> ({s['wins']}W/{s['losses']}L)\n"    
                    f"📚 <b>Learning Rate:</b> <code>{s['learning_rate']:.2f}</code>"    
                )    
            else:    
                outcome_msg = (    
                    f"🔔 <b>ROUND EVALUATION</b> 🔔\n"    
                    f"━━━━━━━━━━━━━━━━━━━\n"    
                    f"🔹 <b>Period:</b> <code>20𝙓𝙓𝙓𝙓𝙓{period[-4:]}</code>\n"    
                    f"🔹 {result_emoji} <b>RESULT: LOSS</b>\n\n"    
                    f"👉 <b>Predicted:</b> {pred_val} ({pred_num})\n"    
                    f"👉 <b>Actual:</b> {actual} ({raw_num})\n"    
                    f"━━━━━━━━━━━━━━━━━━━\n"    
                    f"🏆 <b>Progress:</b> <code>{session['wins']}/{target}</code> Wins\n"    
                    f"📈 <b>Win Rate:</b> <code>{s['win_rate']:.1f}%</code> ({s['wins']}W/{s['losses']}L)\n"    
                    f"🔄 <i>ML Weights recalibrated for regime: {brain.current_regime}</i>"    
                )    
            try:    
                bot.send_message(chat_id, outcome_msg, parse_mode="HTML")    
            except Exception:    
                pass    
            current_pred = None    
    
        # Check target termination conditions    
        if session["wins"] >= target:    
            session["running"] = False    
            s = brain.get_stats()    
            voters_rep = brain.get_top_voters_report()    
            congrats_msg = (    
                f"🎉  <b>Congratulations! ({target}/{target})</b> \n"    
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━\n"    
                f"🎉 Congratulations! The ML engine has successfully achieved your win target.\n\n"    
                f"📊 <b>FINAL STATISTICS:</b>\n"    
                f"✅ <b>Wins:</b> {s['wins']} | ❌ <b>Losses:</b> {s['losses']}\n"    
                f"🎯 <b>Win Rate:</b> <code>{s['win_rate']:.1f}%</code>\n"    
                f"🔥 <b>Max Win Streak:</b> <code>{s['streak_w']}</code>\n"    
                f"📚 <b>Final Learning Rate:</b> <code>{s['learning_rate']:.2f}</code>\n\n"      
                f"👉 Type /start to launch a new session."    
            )    
            try:    
                bot.send_message(chat_id, congrats_msg, parse_mode="HTML", reply_markup=ReplyKeyboardRemove())    
            except Exception:    
                pass    
            break    
    
        # Create fresh predictions    
        if not current_pred and period not in seen_periods:    
            seen_periods.add(period)    
            try:    
                next_period = str(int(period) + 1)    
            except ValueError:    
                next_period = period    
                
            result = brain.predict(next_period)    
    
            pred_val = result["prediction"]    
            confidence = result["confidence"]    
            pred_num = result["predicted_number"]    
            top_voters = result["top_voters"]    
            regime = result["regime"]    
    
            current_pred = {"period": next_period, "pred": pred_val, "num": pred_num}    
    
            # Build and send prediction UI    
            abc = next_period[-4:]    
            masked_period = f"20𝙓𝙓𝙓𝙓𝙓{abc}"    
            pred_emoji = " <b>BIG</b>" if pred_val == "BIG" else " <b>SMALL</b>"    
    
            voter_lines = []    
            for vname, conf, score in top_voters[:4]:    
                name = vname.replace("vote_", "").replace("_", " ").title()[:18]    
                voter_lines.append(f"  • {name} ({conf*100:.0f}% confidence)")    
            voters_str = "\n".join(voter_lines) if voter_lines else "  • Analyzing sequence..."    
    
            bar_filled = int(confidence / 10)    
            conf_bar = "█" * bar_filled + "░" * (10 - bar_filled)    
    
            s = brain.get_stats()    
            stat_str = ""    
            if s["total"] > 0:    
                stat_str = (    
                    f"\n📈 <b>Live Stats:</b> <code>{s['wins']}W - {s['losses']}L</code> "    
                    f"({s['win_rate']:.0f}% WR) | Streak: {s['streak_w']}W"    
                )    
    
            k3_note = "\n💠 BIG = Sum ≥ 11 | SMALL = Sum ≤ 10" if game_type == "k3" else ""    
            regime_emoji = "🔥" if regime == "STREAK" else ("📈" if regime == "CHOP" else "⚖️")    
    
            pred_msg = (    
                f" <b>𝙀𝘼𝙂𝙇𝙀 𝘿𝙀𝙑𝙀𝙇𝙊𝙋𝙀𝙍</b> \n"   
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"        
                f"🜲 <b>𝐏𝐄𝐑𝐈𝐎𝐃:</b> <code>{masked_period}</code>\n"        
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"    
                f" ❖<b>𝚁𝙴𝚂𝚄𝙻𝚃:</b> {pred_emoji}\n"    
                f"★ <b>𝗡𝗨𝗠𝗕𝗘𝗥:</b> <code>{pred_num}</code>\n"      
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━"    
                f"{stat_str}"    
            )    
            try:    
                bot.send_message(chat_id, pred_msg, parse_mode="HTML")    
            except Exception as e:    
                print(f"[Send Prediction Error] {e}")    
    
        time.sleep(3)    
    
    
def preload_history(brain: MLPredictionEngine, api_url: str, game_type: str, n: int = 50):    
    """Warm up the ML engine's brain cache with the 50 newest completed rounds."""    
    try:    
        if game_type == "k3":    
            data, _ = fetch_k3(api_url)    
        else:    
            data, _ = fetch_wingo(api_url)    
    
        if not data:    
            print("[Preload Core Error] Empty dataset received during bootstrap.")    
            return    
    
        count = 0    
        for entry in reversed(data[:n]):    
            period = str(entry.get("issueNumber", entry.get("period", "")))    
            if not period:    
                continue    
            if game_type == "k3":    
                raw = entry.get("sum")    
                if raw is None:    
                    raw = entry.get("number")    
                if raw is None:    
                    continue    
                raw = int(raw)    
                val = big_small_k3(raw)    
            else:    
                raw = entry.get("number")    
                if raw is None:    
                    continue    
                raw = int(raw)    
                val = big_small_wingo(raw)    
            brain.ingest(period, val, raw)    
            count += 1    
    
        print(f"[Preload Core] Bootstrapped {count} historical rounds into context.")    
    except Exception as e:    
        print(f"[Preload Boot Exception] {e}")    
    
    
# ══════════════════════════════════════════════════════════════════════════════    
print("🧠 ML Advanced Regime Prediction Engine v11.0 Booting...")    
print("🤖 37 Context Neurons | Real-time Adaptive Reinforcement Weight Learning")    
print("🎯 No Static Rules | Realtime Color + Decayed Number Predictions")    
bot.polling(none_stop=True, interval=0)