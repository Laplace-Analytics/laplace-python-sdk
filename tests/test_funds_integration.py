"""Integration tests for funds client."""

from datetime import datetime, timezone
from unittest.mock import Mock, patch

import pytest

from laplace import LaplaceClient
from laplace.models import (
    Fund,
    FundStats,
    FundPriceData,
    FundDistribution,
    FundCategory,
    FundAsset,
    FundStatus,
    Region,
    PaginationPageSize,
)
from tests.conftest import MockResponse


class TestFundsIntegration:
    """Integration tests for funds client with real API responses."""

    @patch("httpx.Client")
    def test_get_all_funds(self, mock_httpx_client):
        """Test getting all funds with real API response."""
        # Real API response from /api/v1/fund?region=tr&page=0&pageSize=10
        mock_response_data = [
            {
                "name": "Ak Portföy Altın Fonu",
                "active": True,
                "symbol": "AFA",
                "fundType": "Altın Fonu",
                "assetType": "fund",
                "riskLevel": 3,
                "ownerSymbol": "AKBNK",
                "managementFee": 2.5,
            }
        ]

        mock_client_instance = Mock()
        mock_client_instance.get.return_value = MockResponse(mock_response_data)
        mock_httpx_client.return_value = mock_client_instance

        client = LaplaceClient(api_key="test-key")

        with patch.object(client, "get", return_value=mock_response_data):
            funds = client.funds.get_all(
                region=Region.TR, page=0, page_size=PaginationPageSize.PAGE_SIZE_10
            )

        # Assertions
        assert len(funds) == 1
        assert all(isinstance(fund, Fund) for fund in funds)

        # Test first fund (AFA)
        afa = funds[0]
        assert afa.name == "Ak Portföy Altın Fonu"
        assert afa.symbol == "AFA"
        assert afa.active is True
        assert afa.fund_type == "Altın Fonu"
        assert afa.asset_type == "fund"
        assert afa.risk_level == 3
        assert afa.owner_symbol == "AKBNK"
        assert afa.management_fee == 2.5

    @patch("httpx.Client")
    def test_get_fund_stats(self, mock_httpx_client):
        """Test getting fund stats with real API response."""
        # Real API response from /api/v1/fund/stats?symbol=AFA&region=tr
        mock_response_data = {
            "yearBeta": 0.85,
            "yearStdev": 12.5,
            "ytdReturn": 8.2,
            "yearMomentum": 0.75,
            "yearlyReturn": 15.3,
            "monthlyReturn": 1.2,
            "fiveYearReturn": 45.6,
            "sixMonthReturn": 6.8,
            "threeYearReturn": 28.4,
            "threeMonthReturn": 3.1,
        }

        mock_client_instance = Mock()
        mock_client_instance.get.return_value = MockResponse(mock_response_data)
        mock_httpx_client.return_value = mock_client_instance

        client = LaplaceClient(api_key="test-key")

        with patch.object(client, "get", return_value=mock_response_data):
            fund_stats = client.funds.get_stats(symbol="AFA", region=Region.TR)

        # Assertions
        assert isinstance(fund_stats, FundStats)
        assert fund_stats.year_beta == 0.85
        assert fund_stats.year_stdev == 12.5
        assert fund_stats.ytd_return == 8.2
        assert fund_stats.year_momentum == 0.75
        assert fund_stats.yearly_return == 15.3
        assert fund_stats.monthly_return == 1.2
        assert fund_stats.five_year_return == 45.6
        assert fund_stats.six_month_return == 6.8
        assert fund_stats.three_year_return == 28.4
        assert fund_stats.three_month_return == 3.1

    @patch("httpx.Client")
    def test_get_fund_price(self, mock_httpx_client):
        """Test getting fund price data with real API response."""
        # Real API response from /api/v1/fund/price?symbol=AFA&period=1Y&region=tr
        mock_response_data = [
            {
                "aum": 1500000.00,
                "date": "2024-01-15T00:00:00.000Z",
                "price": 125.50,
                "shareCount": 12000,
                "investorCount": 850,
            }
        ]

        mock_client_instance = Mock()
        mock_client_instance.get.return_value = MockResponse(mock_response_data)
        mock_httpx_client.return_value = mock_client_instance

        client = LaplaceClient(api_key="test-key")

        with patch.object(client, "get", return_value=mock_response_data):
            price_data = client.funds.get_price(symbol="AFA", period="1Y", region=Region.TR)

        # Assertions
        assert len(price_data) == 1
        assert all(isinstance(data, FundPriceData) for data in price_data)

        # Test first price data point
        first_data = price_data[0]
        assert first_data.aum == 1500000.00
        assert isinstance(first_data.date, datetime)
        assert first_data.price == 125.50
        assert first_data.share_count == 12000
        assert first_data.investor_count == 850

    @patch("httpx.Client")
    def test_get_fund_distribution(self, mock_httpx_client):
        """Test getting fund distribution data with real API response."""
        # Real API response from /api/v1/fund/distribution?symbol=AFA&region=tr
        mock_response_data = {
            "categories": [
                {
                    "category": "Altın",
                    "percentage": 85.5,
                    "assets": [
                        {
                            "type": "Altın",
                            "symbol": "XAUUSD",
                            "wholePercentage": 85.5,
                            "categoryPercentage": 100.0,
                        }
                    ],
                }
            ]
        }

        mock_client_instance = Mock()
        mock_client_instance.get.return_value = MockResponse(mock_response_data)
        mock_httpx_client.return_value = mock_client_instance

        client = LaplaceClient(api_key="test-key")

        with patch.object(client, "get", return_value=mock_response_data):
            distribution = client.funds.get_distribution(symbol="AFA", region=Region.TR)

        # Assertions
        assert isinstance(distribution, FundDistribution)
        assert len(distribution.categories) == 1
        assert all(isinstance(category, FundCategory) for category in distribution.categories)

        # Test first category (Altın)
        gold_category = distribution.categories[0]
        assert gold_category.category == "Altın"
        assert gold_category.percentage == 85.5
        assert len(gold_category.assets) == 1
        assert all(isinstance(asset, FundAsset) for asset in gold_category.assets)

        gold_asset = gold_category.assets[0]
        assert gold_asset.type == "Altın"
        assert gold_asset.symbol == "XAUUSD"
        assert gold_asset.whole_percentage == 85.5
        assert gold_asset.category_percentage == 100.0

    @pytest.mark.parametrize(
        "status, expected_params",
        [
            (None, {"region": "tr", "page": 0, "pageSize": 10}),
            (
                FundStatus.IN_LIQUIDATION,
                {"region": "tr", "page": 0, "pageSize": 10, "status": "IN_LIQUIDATION"},
            ),
        ],
        ids=["no status omits param", "status sent as wire value"],
    )
    @patch("httpx.Client")
    def test_get_all_funds_status(self, mock_httpx_client, status, expected_params):
        mock_response_data = [
            {
                "assetType": "fund",
                "name": "ABC Fonu",
                "symbol": "ABC",
                "active": False,
                "status": "IN_LIQUIDATION",
                "statusEffectiveDate": "2026-09-17T00:00:00Z",
                "statusSource": "SPK 2026/60",
                "managementFee": 2.8,
                "riskLevel": 4,
                "fundType": "STOCK_UMBRELLA_FUND",
                "ownerSymbol": "VVP",
            }
        ]
        client = LaplaceClient(api_key="test-key")

        with patch.object(client, "get", return_value=mock_response_data) as mock_get:
            funds = client.funds.get_all(status=status)

        mock_get.assert_called_once_with("v1/fund", params=expected_params)
        assert funds[0].status == "IN_LIQUIDATION"
        assert funds[0].status_effective_date == datetime(2026, 9, 17, tzinfo=timezone.utc)
        assert funds[0].status_source == "SPK 2026/60"

    @patch("httpx.Client")
    def test_get_fund_stats_status(self, mock_httpx_client):
        mock_response_data = {
            "yearBeta": 1.0,
            "yearStdev": 1.0,
            "ytdReturn": 1.0,
            "yearMomentum": 1.0,
            "yearlyReturn": 1.0,
            "monthlyReturn": 1.0,
            "fiveYearReturn": 1.0,
            "sixMonthReturn": 1.0,
            "threeYearReturn": 1.0,
            "threeMonthReturn": 1.0,
            "fundStatus": {"active": True, "status": "ACTIVE"},
        }
        client = LaplaceClient(api_key="test-key")

        with patch.object(client, "get", return_value=mock_response_data):
            stats = client.funds.get_stats(symbol="AFA")

        assert stats.fund_status.active is True
        assert stats.fund_status.status == "ACTIVE"
        assert stats.fund_status.status_effective_date is None
        assert stats.fund_status.status_source is None

    @pytest.mark.parametrize(
        "date, expected_params",
        [
            (None, {"symbol": "AFA", "region": "tr"}),
            (datetime(2026, 11, 3), {"symbol": "AFA", "region": "tr", "date": "2026-11-03"}),
        ],
        ids=["no date omits param", "date sent as YYYY-MM-DD"],
    )
    @patch("httpx.Client")
    def test_get_fund_distribution_params(self, mock_httpx_client, date, expected_params):
        client = LaplaceClient(api_key="test-key")

        with patch.object(client, "get", return_value=DISTRIBUTION_PAYLOAD) as mock_get:
            distribution = client.funds.get_distribution(symbol="AFA", date=date)

        mock_get.assert_called_once_with("v1/fund/distribution", params=expected_params)
        assert_distribution_payload(distribution)
        assert distribution.fund_status.active is False
        assert distribution.fund_status.status == "SUSPENDED"
        assert distribution.fund_status.status_effective_date == datetime(
            2026, 10, 1, tzinfo=timezone.utc
        )
        assert distribution.fund_status.status_source == "SPK 2026/55"

    @patch("httpx.Client")
    def test_get_fund_distribution_history(self, mock_httpx_client):
        payload = dict(DISTRIBUTION_PAYLOAD)
        del payload["fundStatus"]
        client = LaplaceClient(api_key="test-key")

        with patch.object(client, "get", return_value=[payload]) as mock_get:
            history = client.funds.get_distribution_history(symbol="AFA")

        mock_get.assert_called_once_with(
            "v1/fund/distribution/history", params={"symbol": "AFA", "region": "tr"}
        )
        assert len(history) == 1
        assert_distribution_payload(history[0])
        assert history[0].fund_status is None

    @pytest.mark.parametrize(
        "kwargs, expected_params",
        [
            ({}, {"region": "tr"}),
            (
                {
                    "symbol": "HEB",
                    "stock_symbol": "VBTYZ",
                    "page": 0,
                    "page_size": PaginationPageSize.PAGE_SIZE_20,
                },
                {
                    "region": "tr",
                    "symbol": "HEB",
                    "stockSymbol": "VBTYZ",
                    "page": 0,
                    "pageSize": 20,
                },
            ),
        ],
        ids=["no filters sends only region", "all filters use wire names"],
    )
    @patch("httpx.Client")
    def test_get_fund_major_holders(self, mock_httpx_client, kwargs, expected_params):
        mock_response_data = [
            {
                "fundSymbols": ["HEB", "HES"],
                "holderName": "AXA HAYAT VE EMEKLİLİK A.Ş.",
                "holderType": "PENSION_COMPANY",
                "publishedDate": "2026-11-30T10:22:00Z",
                "disclosureIndex": 1703610,
                "kapUrl": "https://www.kap.org.tr/tr/Bildirim/1703610",
                "subject": "Fon Kurucusu Tarafından Yapılan Pay Alım Satım Bildirimi",
                "positions": [
                    {
                        "symbol": "VBTYZ",
                        "issuerName": "VBT YAZILIM A.Ş.",
                        "ownershipRatio": 2.99,
                        "previousOwnershipRatio": 3.01,
                        "ownershipBasis": "FREE_FLOAT",
                        "transactionDate": "2026-11-27T00:00:00Z",
                    },
                    {
                        "symbol": "TUPRS",
                        "issuerName": "TÜPRAŞ-TÜRKİYE PETROL RAFİNERİLERİ A.Ş.",
                        "ownershipRatio": 5.02,
                        "previousOwnershipRatio": None,
                        "ownershipBasis": "CAPITAL",
                        "transactionDate": None,
                    },
                ],
            }
        ]
        client = LaplaceClient(api_key="test-key")

        with patch.object(client, "get", return_value=mock_response_data) as mock_get:
            disclosures = client.funds.get_major_holders(**kwargs)

        mock_get.assert_called_once_with("v1/fund/major-holders", params=expected_params)
        disclosure = disclosures[0]
        assert disclosure.fund_symbols == ["HEB", "HES"]
        assert disclosure.holder_name == "AXA HAYAT VE EMEKLİLİK A.Ş."
        assert disclosure.holder_type == "PENSION_COMPANY"
        assert disclosure.published_date == datetime(2026, 11, 30, 10, 22, tzinfo=timezone.utc)
        assert disclosure.disclosure_index == 1703610
        assert disclosure.kap_url == "https://www.kap.org.tr/tr/Bildirim/1703610"
        first, second = disclosure.positions
        assert first.issuer_name == "VBT YAZILIM A.Ş."
        assert first.ownership_ratio == 2.99
        assert first.previous_ownership_ratio == 3.01
        assert first.ownership_basis == "FREE_FLOAT"
        assert first.transaction_date == datetime(2026, 11, 27, tzinfo=timezone.utc)
        assert second.previous_ownership_ratio is None
        assert second.transaction_date is None
        assert second.ownership_basis == "CAPITAL"

    @patch("httpx.Client")
    def test_get_fund_price_v2(self, mock_httpx_client):
        mock_response_data = {
            "fundStatus": {"active": True, "status": "ACTIVE"},
            "prices": [
                {
                    "aum": 1000.0,
                    "date": "2026-11-28T00:00:00Z",
                    "price": 1.5,
                    "shareCount": 500.0,
                    "investorCount": 10,
                }
            ],
        }
        client = LaplaceClient(api_key="test-key")

        with patch.object(client, "get", return_value=mock_response_data) as mock_get:
            prices = client.funds.get_price_v2(symbol="AFA", period="1A")

        mock_get.assert_called_once_with(
            "v2/fund/price", params={"symbol": "AFA", "period": "1A", "region": "tr"}
        )
        assert prices.fund_status.status == "ACTIVE"
        assert prices.prices[0].share_count == 500.0
        assert prices.prices[0].investor_count == 10
        assert prices.prices[0].date == datetime(2026, 11, 28, tzinfo=timezone.utc)


DISTRIBUTION_PAYLOAD = {
    "date": "2026-11-28T00:00:00Z",
    "publishedDate": "2026-11-30T13:03:57Z",
    "categoryAsOfDate": "2026-11-28T00:00:00Z",
    "holdingsPublishedDate": "2026-11-30T13:03:57Z",
    "periodEndDate": "2026-10-31T00:00:00Z",
    "categories": [
        {
            "category": "Hisse Senedi",
            "percentage": 80.0,
            "assets": [
                {
                    "type": "BIST_STOCK",
                    "symbol": "TUPRS",
                    "wholePercentage": 10.0,
                    "categoryPercentage": 12.5,
                    "quantity": 2000.0,
                    "marketValue": 340000.0,
                },
                {
                    "type": "BIST_STOCK",
                    "symbol": "THYAO",
                    "wholePercentage": 5.0,
                    "categoryPercentage": 6.25,
                    "quantity": None,
                    "marketValue": None,
                },
            ],
        }
    ],
    "otherHoldings": [
        {
            "type": "REVERSE_REPO",
            "code": "TRTR",
            "name": "Ters Repo",
            "wholePercentage": 12.5,
            "quantity": 1000000,
            "marketValue": 1005000,
        },
        {
            "type": "OTHER",
            "code": "F_ISCTR0526",
            "name": "ISCTR Vadeli İşlem Sözleşmesi",
            "wholePercentage": None,
            "quantity": -50,
            "marketValue": None,
        },
    ],
    "fundStatus": {
        "active": False,
        "status": "SUSPENDED",
        "statusEffectiveDate": "2026-10-01T00:00:00Z",
        "statusSource": "SPK 2026/55",
    },
}


def assert_distribution_payload(distribution):
    assert distribution.date == datetime(2026, 11, 28, tzinfo=timezone.utc)
    assert distribution.published_date == datetime(2026, 11, 30, 13, 3, 57, tzinfo=timezone.utc)
    assert distribution.category_as_of_date == datetime(2026, 11, 28, tzinfo=timezone.utc)
    assert distribution.holdings_published_date == datetime(
        2026, 11, 30, 13, 3, 57, tzinfo=timezone.utc
    )
    assert distribution.period_end_date == datetime(2026, 10, 31, tzinfo=timezone.utc)
    priced, unpriced = distribution.categories[0].assets
    assert priced.quantity == 2000.0
    assert priced.market_value == 340000.0
    assert unpriced.quantity is None
    assert unpriced.market_value is None
    repo, future = distribution.other_holdings
    assert repo.type == "REVERSE_REPO"
    assert repo.code == "TRTR"
    assert repo.name == "Ters Repo"
    assert repo.whole_percentage == 12.5
    assert repo.quantity == 1000000
    assert repo.market_value == 1005000
    assert future.whole_percentage is None
    assert future.quantity == -50
    assert future.market_value is None


class TestFundsRealIntegration:
    """Real integration tests (requires API key)."""

    @pytest.mark.integration
    def test_real_get_all_funds(self, integration_client: LaplaceClient):
        """Test real API call for getting all funds."""
        funds = integration_client.funds.get_all(
            region=Region.TR, page=0, page_size=PaginationPageSize.PAGE_SIZE_10
        )

        assert len(funds) >= 0
        assert all(isinstance(fund, Fund) for fund in funds)
        assert all(fund.name for fund in funds)
        assert all(fund.symbol for fund in funds)
        assert all(fund.fund_type for fund in funds)
        assert all(fund.asset_type for fund in funds)
        assert all(fund.risk_level >= 0 for fund in funds)
        assert all(fund.owner_symbol for fund in funds)
        assert all(fund.management_fee >= 0 for fund in funds)

    @pytest.mark.integration
    def test_real_get_fund_stats(self, integration_client: LaplaceClient):
        """Test real API call for getting fund stats."""
        # First get a fund to get a valid symbol
        funds = integration_client.funds.get_all(
            region=Region.TR, page=0, page_size=PaginationPageSize.PAGE_SIZE_10
        )
        assert len(funds) > 0

        fund_symbol = funds[0].symbol

        fund_stats = integration_client.funds.get_stats(symbol=fund_symbol, region=Region.TR)

        assert isinstance(fund_stats, FundStats)

        stats_to_check = [
            fund_stats.year_beta,
            fund_stats.year_stdev,
            fund_stats.ytd_return,
            fund_stats.year_momentum,
            fund_stats.yearly_return,
            fund_stats.monthly_return,
            fund_stats.five_year_return,
            fund_stats.six_month_return,
            fund_stats.three_year_return,
            fund_stats.three_month_return,
        ]

        for stat in stats_to_check:
            assert isinstance(stat, (float, int)), f"Expected float/int but got {type(stat)} for value {stat}"

    @pytest.mark.integration
    def test_real_get_fund_price(self, integration_client: LaplaceClient):
        """Test real API call for getting fund price data."""
        # First get a fund to get a valid symbol
        funds = integration_client.funds.get_all(
            region=Region.TR, page=0, page_size=PaginationPageSize.PAGE_SIZE_10
        )
        assert len(funds) > 0

        fund_symbol = funds[0].symbol

        price_data = integration_client.funds.get_price(
            symbol=fund_symbol, period="1Y", region=Region.TR
        )

        assert len(price_data) >= 0
        assert all(isinstance(data, FundPriceData) for data in price_data)

        # Test items if any exist
        if price_data:
            assert all(data.aum >= 0 for data in price_data)
            assert all(isinstance(data.date, datetime) for data in price_data)
            assert all(data.price >= 0 for data in price_data)
            assert all(data.share_count >= 0 for data in price_data)
            assert all(data.investor_count >= 0 for data in price_data)

    @pytest.mark.integration
    def test_real_get_fund_distribution(self, integration_client: LaplaceClient):
        """Test real API call for getting fund distribution data."""
        # First get a fund to get a valid symbol
        funds = integration_client.funds.get_all(
            region=Region.TR, page=0, page_size=PaginationPageSize.PAGE_SIZE_10
        )
        assert len(funds) > 0

        fund_symbol = funds[0].symbol

        distribution = integration_client.funds.get_distribution(
            symbol=fund_symbol, region=Region.TR
        )

        assert isinstance(distribution, FundDistribution)
        assert len(distribution.categories) >= 0
        assert all(isinstance(category, FundCategory) for category in distribution.categories)

        # Test categories if any exist
        if distribution.categories:
            assert all(category.category for category in distribution.categories)
            assert all(category.percentage >= 0 for category in distribution.categories)

            # Test assets if any exist
            for category in distribution.categories:
                if category.assets:
                    assert all(isinstance(asset, FundAsset) for asset in category.assets)
                    assert all(asset.type for asset in category.assets)
                    assert all(asset.symbol for asset in category.assets)
                    assert all(asset.whole_percentage >= 0 for asset in category.assets)
                    assert all(asset.category_percentage >= 0 for asset in category.assets)
