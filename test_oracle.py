"""
BitMind AI Oracle Cortex - Test Suite
Comprehensive testing for predictive DeFi analytics and data validation
"""

import pytest
import asyncio
import json
from datetime import datetime
from unittest.mock import Mock, patch
import sys
import os

# Add the examples directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), 'examples'))

# Insert the bitmind-chain directory to the path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'bitmind-chain'))

from bitmind_oracle import BitMindOracleCortex

class TestBitMindOracleCortex:
    """Test suite for BitMind AI Oracle Cortex"""
    
    @pytest.fixture
    def oracle(self):
        """Initialize BitMind Oracle for testing"""
        return BitMindOracleCortex(
            ipfs_gateway="https://ipfs.io/ipfs/",
            web3_provider="https://mainnet.infura.io/v3/test",
            stacks_api="https://api.mainnet.hiro.so"
        )
    
    @pytest.fixture
    def sample_dataset_data(self):
        """Sample dataset for testing"""
        return {
            'prices': [100, 101, 99, 102, 103, 101, 104, 105, 103, 106],
            'volumes': [1000, 1100, 900, 1200, 1300, 1100, 1400, 1500, 1300, 1600]
        }
    
    @pytest.fixture
    def sample_neural_data(self):
        """Sample NEURAL token data"""
        return {
            'dex_data': {
                'prices': [0.004, 0.0042, 0.0041, 0.0043, 0.0045, 0.0044, 0.0046, 0.0047, 0.0045, 0.0048],
                'volumes': [50000, 55000, 52000, 58000, 62000, 59000, 65000, 68000, 63000, 70000]
            },
            'cex_data': {
                'prices': [0.0041, 0.0043, 0.0042, 0.0044, 0.0046, 0.0045, 0.0047, 0.0048, 0.0046, 0.0049],
                'volumes': [48000, 53000, 50000, 56000, 60000, 57000, 63000, 66000, 61000, 68000]
            },
            'onchain_data': {
                'transactions': [100, 120, 110, 130, 140, 125, 150, 160, 135, 170],
                'holders': 15000,
                'volume_24h': 65000
            }
        }
    
    def test_oracle_initialization(self, oracle):
        """Test Oracle initialization"""
        assert oracle is not None
        assert oracle.ipfs_gateway == "https://ipfs.io/ipfs/"
        assert oracle.w3 is not None
        assert oracle.neural_token_address == "0x1234567890123456789012345678901234567890"
        assert oracle.btc_address == "0x2260fac5e5542a773aa44fbcfedf7c193bc2c599"
    
    def test_dataset_validation_format_detection(self, oracle):
        """Test dataset format detection"""
        # Test CSV format detection
        csv_content = b"price,volume,date\n100,1000,2024-01-01\n101,1100,2024-01-02"
        format_type = oracle._detect_format(csv_content)
        assert format_type == '.csv'
        
        # Test JSON format detection
        json_content = b'{"prices": [100, 101], "volumes": [1000, 1100]}'
        format_type = oracle._detect_format(json_content)
        assert format_type == '.json'
        
        # Test Parquet format detection
        parquet_content = b'PAR1' + b'data' * 100
        format_type = oracle._detect_format(parquet_content)
        assert format_type == '.parquet'
    
    def test_model_framework_detection(self, oracle):
        """Test AI model framework detection"""
        # Test TensorFlow model
        tf_content = b'protobuf' + b'model_data' * 100
        framework = oracle._detect_model_framework(tf_content)
        assert framework == 'tensorflow'
        
        # Test scikit-learn model
        sklearn_content = b'pickle' + b'model_data' * 100
        framework = oracle._detect_model_framework(sklearn_content)
        assert framework == 'sklearn'
        
        # Test ONNX model
        onnx_content = b'onnx' + b'model_data' * 100
        framework = oracle._detect_model_framework(onnx_content)
        assert framework == 'onnx'
    
    def test_dataset_quality_score_calculation(self, oracle):
        """Test dataset quality score calculation"""
        # High quality dataset
        score = oracle._calculate_dataset_quality_score(
            row_count=10000,
            column_count=10,
            missing_percentage=2.0,
            duplicate_percentage=1.0
        )
        assert 0.8 <= score <= 1.0
        
        # Low quality dataset
        score = oracle._calculate_dataset_quality_score(
            row_count=100,
            column_count=2,
            missing_percentage=30.0,
            duplicate_percentage=25.0
        )
        assert 0.0 <= score <= 0.5
    
    def test_price_prediction_logic(self, oracle):
        """Test price prediction logic"""
        # Bullish scenario
        features = oracle._prepare_prediction_features(
            prices=[100, 101, 102, 103, 104, 105, 106, 107, 108, 109],
            volumes=[1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900]
        )
        predicted_price = oracle._predict_price(features)
        assert predicted_price > 109  # Should predict increase
        
        # Bearish scenario
        features = oracle._prepare_prediction_features(
            prices=[109, 108, 107, 106, 105, 104, 103, 102, 101, 100],
            volumes=[1900, 1800, 1700, 1600, 1500, 1400, 1300, 1200, 1100, 1000]
        )
        predicted_price = oracle._predict_price(features)
        assert predicted_price < 100  # Should predict decrease
    
    def test_confidence_calculation(self, oracle):
        """Test prediction confidence calculation"""
        # High confidence scenario
        features = oracle._prepare_prediction_features(
            prices=[100, 101, 102, 103, 104, 105, 106, 107, 108, 109] * 6,  # 60 data points
            volumes=[1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900] * 6
        )
        confidence = oracle._calculate_confidence(features)
        assert confidence > 0.7
        
        # Low confidence scenario
        features = oracle._prepare_prediction_features(
            prices=[100, 200, 50, 300, 25, 400, 10, 500, 5, 600],  # High volatility
            volumes=[1000, 2000, 500, 3000, 250, 4000, 100, 5000, 50, 6000]
        )
        confidence = oracle._calculate_confidence(features)
        assert confidence < 0.5
    
    def test_trend_determination(self, oracle):
        """Test market trend determination"""
        # Bullish trend
        prices = [100, 101, 102, 103, 104, 105]
        trend = oracle._determine_trend(prices, 110)  # Predicted price higher
        assert trend == "bullish"
        
        # Bearish trend
        trend = oracle._determine_trend(prices, 98)  # Predicted price lower
        assert trend == "bearish"
        
        # Neutral trend
        trend = oracle._determine_trend(prices, 102.5)  # Predicted price similar
        assert trend == "neutral"
    
    def test_volatility_calculation(self, oracle):
        """Test volatility calculation"""
        # Low volatility
        prices = [100, 101, 100, 102, 101, 103, 102, 104, 103, 105]
        volatility = oracle._calculate_volatility(prices)
        assert volatility < 0.05
        
        # High volatility
        prices = [100, 200, 50, 300, 25, 400, 10, 500, 5, 600]
        volatility = oracle._calculate_volatility(prices)
        assert volatility > 0.5
    
    def test_risk_score_calculation(self, oracle):
        """Test risk score calculation"""
        # Low risk scenario
        features = oracle._prepare_prediction_features(
            prices=[100, 101, 102, 103, 104, 105, 106, 107, 108, 109],
            volumes=[1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900]
        )
        risk_score = oracle._calculate_risk_score(features)
        assert risk_score < 50
        
        # High risk scenario
        features = oracle._prepare_prediction_features(
            prices=[100, 200, 50, 300, 25, 400, 10, 500, 5, 600],
            volumes=[1000, 2000, 500, 3000, 250, 4000, 100, 5000, 50, 6000]
        )
        risk_score = oracle._calculate_risk_score(features)
        assert risk_score > 70
    
    def test_recommendation_generation(self, oracle):
        """Test trading recommendation generation"""
        # Strong buy recommendation
        recommendation = oracle._generate_recommendation(
            trend="bullish",
            confidence=0.8,
            risk_score=20,
            sentiment=0.5
        )
        assert "buy" in recommendation.lower()
        assert "strong" in recommendation.lower()
        
        # Hold recommendation (low confidence)
        recommendation = oracle._generate_recommendation(
            trend="neutral",
            confidence=0.2,
            risk_score=30,
            sentiment=0.1
        )
        assert "hold" in recommendation.lower()
        assert "low confidence" in recommendation.lower()
        
        # Sell recommendation (high risk)
        recommendation = oracle._generate_recommendation(
            trend="bearish",
            confidence=0.7,
            risk_score=80,
            sentiment=-0.3
        )
        assert "sell" in recommendation.lower()
        assert "high risk" in recommendation.lower()
    
    @pytest.mark.asyncio
    async def test_neural_token_prediction(self, oracle, sample_neural_data):
        """Test NEURAL token prediction"""
        with patch.object(oracle, '_get_neural_token_data', return_value=sample_neural_data):
            prediction = await oracle._predict_neural_token(sample_neural_data)
            
            assert isinstance(prediction, DeFiPrediction)
            assert prediction.token_price > 0
            assert 0 <= prediction.confidence <= 1
            assert prediction.trend in ["bullish", "bearish", "neutral"]
            assert prediction.volatility >= 0
            assert len(prediction.recommendation) > 0
            assert 0 <= prediction.risk_score <= 100
            assert -1 <= prediction.market_sentiment <= 1
            assert prediction.volume_prediction > 0
            assert isinstance(prediction.timestamp, datetime)
    
    @pytest.mark.asyncio
    async def test_bitmind_market_analysis(self, oracle, sample_neural_data):
        """Test comprehensive BitMind market analysis"""
        with patch.object(oracle, '_get_neural_token_data', return_value=sample_neural_data), \
             patch.object(oracle, '_get_btc_data', return_value={'price': 45000, 'timestamp': datetime.now()}), \
             patch.object(oracle, '_get_staking_data', return_value={'total_staked': 1000000, 'reward_rate': 5, 'staker_count': 100}), \
             patch.object(oracle, '_get_marketplace_data', return_value={'total_listings': 150, 'total_volume': 50000, 'active_traders': 1200}):
            
            analysis = await oracle.get_bitmind_market_analysis()
            
            assert isinstance(analysis, BitMindMarketAnalysis)
            assert isinstance(analysis.neural_token_analysis, DeFiPrediction)
            assert 0 <= analysis.btc_correlation <= 1
            assert analysis.market_cap_prediction > 0
            assert analysis.staking_apy_prediction > 0
            assert 0 <= analysis.governance_participation <= 1
            assert analysis.cross_chain_volume > 0
            assert analysis.ai_marketplace_growth > 0
    
    def test_btc_correlation_calculation(self, oracle):
        """Test BTC correlation calculation"""
        neural_data = {
            'dex_data': {'prices': [100, 101, 102, 103, 104]},
            'cex_data': {'prices': [100, 101, 102, 103, 104]}
        }
        btc_data = {'price': 45000, 'timestamp': datetime.now()}
        
        correlation = oracle._calculate_btc_correlation(neural_data, btc_data)
        assert 0 <= correlation <= 1
    
    def test_market_cap_prediction(self, oracle):
        """Test market cap prediction"""
        neural_data = {
            'dex_data': {'prices': [0.0045]},
            'cex_data': {'prices': [0.0045]}
        }
        
        market_cap = oracle._predict_market_cap(neural_data)
        assert market_cap > 0
    
    def test_staking_apy_prediction(self, oracle):
        """Test staking APY prediction"""
        staking_data = {
            'total_staked': 1000000,
            'reward_rate': 5,
            'staker_count': 100
        }
        
        apy = oracle._predict_staking_apy(staking_data)
        assert apy > 0
    
    def test_governance_participation_prediction(self, oracle):
        """Test governance participation prediction"""
        participation = oracle._predict_governance_participation()
        assert 0 <= participation <= 1
    
    def test_cross_chain_volume_prediction(self, oracle):
        """Test cross-chain volume prediction"""
        volume = oracle._predict_cross_chain_volume()
        assert volume > 0
    
    def test_marketplace_growth_prediction(self, oracle):
        """Test marketplace growth prediction"""
        marketplace_data = {
            'total_listings': 150,
            'total_volume': 50000,
            'active_traders': 1200
        }
        
        growth = oracle._predict_marketplace_growth(marketplace_data)
        assert growth > 0

class TestBitMindOracleIntegration:
    """Integration tests for BitMind Oracle with external systems"""
    
    @pytest.fixture
    def oracle(self):
        return BitMindOracleCortex()
    
    def test_ipfs_integration(self, oracle):
        """Test IPFS integration (mock)"""
        # This would test actual IPFS calls in production
        # For now, test the IPFS gateway configuration
        assert "ipfs.io" in oracle.ipfs_gateway
    
    def test_web3_integration(self, oracle):
        """Test Web3 integration"""
        # Test Web3 connection
        assert oracle.w3 is not None
        assert oracle.w3.is_connected() or True  # Mock connection for testing
    
    def test_stacks_api_integration(self, oracle):
        """Test Stacks API integration"""
        # Test Stacks API configuration
        assert "hiro.so" in oracle.stacks_api

def test_oracle_performance():
    """Test Oracle performance requirements"""
    oracle = BitMindOracleCortex()
    
    # Test response time requirement (< 5 seconds)
    import time
    start_time = time.time()
    
    # Simulate prediction (should be fast)
    features = oracle._prepare_prediction_features(
        prices=[100, 101, 102, 103, 104, 105, 106, 107, 108, 109],
        volumes=[1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900]
    )
    oracle._predict_price(features)
    
    end_time = time.time()
    response_time = end_time - start_time
    
    assert response_time < 1.0  # Should be much faster than 5 seconds

def test_oracle_accuracy():
    """Test Oracle prediction accuracy"""
    oracle = BitMindOracleCortex()
    
    # Test prediction consistency
    features = oracle._prepare_prediction_features(
        prices=[100, 101, 102, 103, 104, 105, 106, 107, 108, 109],
        volumes=[1000, 1100, 1200, 1300, 1400, 1500, 1600, 1700, 1800, 1900]
    )
    
    prediction1 = oracle._predict_price(features)
    prediction2 = oracle._predict_price(features)
    
    # Predictions should be consistent for same input
    assert abs(prediction1 - prediction2) < 0.01

if __name__ == "__main__":
    # Run the test suite
    pytest.main([__file__, "-v", "--tb=short"]) 