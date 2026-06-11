"""
Unit tests for TradeManager module
"""

import unittest
import asyncio
from trade_manager import TradeManager, Trade, TradeStatus


class TestTradeManager(unittest.TestCase):
    """Test cases for TradeManager"""

    def setUp(self):
        """Set up test fixtures"""
        self.manager = TradeManager()

    def test_create_trade(self):
        """Test creating a trade"""
        async def run_test():
            trade = await self.manager.create_trade("EVEN", 0.75)
            
            self.assertIsNotNone(trade)
            self.assertEqual(trade.prediction, "EVEN")
            self.assertEqual(trade.confidence, 0.75)
            self.assertIn(trade.trade_id, self.manager.active_trades)

        asyncio.run(run_test())

    def test_close_trade(self):
        """Test closing a trade"""
        async def run_test():
            # Create trade
            trade = await self.manager.create_trade("EVEN", 0.75)
            trade_id = trade.trade_id
            
            # Close trade
            closed = await self.manager.close_trade(
                trade_id, 12.0, TradeStatus.WON
            )
            
            self.assertIsNotNone(closed)
            self.assertEqual(closed.status, TradeStatus.WON)
            self.assertNotIn(trade_id, self.manager.active_trades)
            self.assertIn(closed, self.manager.trade_history)

        asyncio.run(run_test())

    def test_max_concurrent_trades(self):
        """Test max concurrent trades limit"""
        async def run_test():
            manager = TradeManager(max_concurrent=2)
            
            # Create 2 trades
            trade1 = await manager.create_trade("EVEN", 0.75)
            trade2 = await manager.create_trade("ODD", 0.65)
            
            self.assertEqual(len(manager.active_trades), 2)
            
            # Try to create 3rd trade (should fail)
            trade3 = await manager.create_trade("EVEN", 0.80)
            
            self.assertIsNone(trade3)
            self.assertEqual(len(manager.active_trades), 2)

        asyncio.run(run_test())

    def test_get_account_stats(self):
        """Test account statistics"""
        async def run_test():
            # Create and close some trades
            trade1 = await self.manager.create_trade("EVEN", 0.75)
            await self.manager.close_trade(
                trade1.trade_id, 12.0, TradeStatus.WON
            )
            
            trade2 = await self.manager.create_trade("ODD", 0.65)
            await self.manager.close_trade(
                trade2.trade_id, 8.0, TradeStatus.LOST
            )
            
            stats = self.manager.get_account_stats()
            
            self.assertEqual(stats["total_trades"], 2)
            self.assertEqual(stats["won_trades"], 1)
            self.assertEqual(stats["lost_trades"], 1)
            self.assertEqual(stats["win_rate"], 50.0)

        asyncio.run(run_test())

    def test_trade_dict_conversion(self):
        """Test converting trade to dictionary"""
        async def run_test():
            trade = await self.manager.create_trade("EVEN", 0.75)
            trade_dict = trade.to_dict()
            
            self.assertIn("trade_id", trade_dict)
            self.assertIn("prediction", trade_dict)
            self.assertIn("amount", trade_dict)
            self.assertIn("confidence", trade_dict)
            self.assertIn("status", trade_dict)

        asyncio.run(run_test())


if __name__ == "__main__":
    unittest.main()
