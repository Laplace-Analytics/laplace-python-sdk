"""Funds client for Laplace API."""

from datetime import datetime
from typing import List, Optional

from laplace.base import BaseClient

from .models import (
    Fund,
    FundStats,
    FundPriceData,
    FundDistribution,
    FundMajorHolderDisclosure,
    FundPrices,
    FundStatus,
    Region,
    PaginationPageSize,
)


class FundsClient(BaseClient):
    """Client for fund-related API endpoints."""

    def __init__(self, base_client: BaseClient):
        """Initialize the funds client.

        Args:
            base_client: The base Laplace client instance
        """
        self._client = base_client

    def get_all(
        self,
        region: Region = Region.TR,
        page: int = 0,
        page_size: PaginationPageSize = PaginationPageSize.PAGE_SIZE_10,
        status: Optional[FundStatus] = None,
    ) -> List[Fund]:
        """Retrieve all funds.

        Args:
            region: Region code (default: tr)
            page: Page number (default: 0)
            page_size: Page size (default: 10)
            status: Only list funds with this lifecycle status. When omitted, every fund
                is listed, closed ones included.

        Returns:
            List[Fund]: List of funds
        """
        params = {"region": region.value, "page": page, "pageSize": page_size.value}
        if status is not None:
            params["status"] = status.value

        response = self._client.get("v1/fund", params=params)
        return [Fund(**data) for data in response]

    def get_stats(self, symbol: str, region: Region = Region.TR) -> FundStats:
        """Retrieve stats for a TEFAS fund.

        Args:
            symbol: Fund symbol (e.g., "AFA")
            region: Region code (only 'tr' is supported) (default: tr)

        Returns:
            FundStats: Fund statistics
        """
        if region != Region.TR:
            raise ValueError("Fund stats endpoint only works with the 'tr' region")

        params = {"symbol": symbol, "region": region.value}

        response = self._client.get("v1/fund/stats", params=params)
        return FundStats(**response)

    def get_price(
        self, symbol: str, period: str, region: Region = Region.TR
    ) -> List[FundPriceData]:
        """Retrieve historical price data for a TEFAS fund.

        Args:
            symbol: Fund symbol (e.g., "AFA")
            period: Period (1H, 1A, 3A, 1Y, 3Y, 5Y)
            region: Region code (only 'tr' is supported) (default: tr)

        Returns:
            List[FundPriceData]: List of fund price data
        """
        if region != Region.TR:
            raise ValueError("Fund price endpoint only works with the 'tr' region")

        params = {"symbol": symbol, "period": period, "region": region.value}

        response = self._client.get("v1/fund/price", params=params)
        return [FundPriceData(**data) for data in response]

    def get_distribution(
        self, symbol: str, region: Region = Region.TR, date: Optional[datetime] = None
    ) -> FundDistribution:
        """Retrieve distribution data for a TEFAS fund.

        Args:
            symbol: Fund symbol (e.g., "AFA")
            region: Region code (only 'tr' is supported) (default: tr)
            date: Day the KAP portfolio report was published (only the date part is sent).
                When omitted, the latest report is returned.

        Returns:
            FundDistribution: Fund distribution data

        Raises:
            LaplaceAPIError: With status_code 404 when no report was published on date.
        """
        if region != Region.TR:
            raise ValueError("Fund distribution endpoint only works with the 'tr' region")

        params = {"symbol": symbol, "region": region.value}
        if date is not None:
            params["date"] = date.strftime("%Y-%m-%d")

        response = self._client.get("v1/fund/distribution", params=params)
        return FundDistribution(**response)

    def get_distribution_history(
        self, symbol: str, region: Region = Region.TR
    ) -> List[FundDistribution]:
        """Retrieve every stored KAP portfolio distribution report of a TEFAS fund.

        Args:
            symbol: Fund symbol (e.g., "AFA")
            region: Region code (only 'tr' is supported) (default: tr)

        Returns:
            List[FundDistribution]: Reports, newest first, without fund_status
        """
        if region != Region.TR:
            raise ValueError("Fund distribution history endpoint only works with the 'tr' region")

        params = {"symbol": symbol, "region": region.value}

        response = self._client.get("v1/fund/distribution/history", params=params)
        return [FundDistribution(**data) for data in response]

    def get_major_holders(
        self,
        region: Region = Region.TR,
        symbol: Optional[str] = None,
        stock_symbol: Optional[str] = None,
        page: Optional[int] = None,
        page_size: Optional[PaginationPageSize] = None,
    ) -> List[FundMajorHolderDisclosure]:
        """Retrieve KAP disclosures of fund founders' stakes in Borsa Istanbul companies.

        Each disclosure reports the combined stake the founder's funds hold in a company.

        Args:
            region: Region code (only 'tr' is supported) (default: tr)
            symbol: Only disclosures that include this fund (optional)
            stock_symbol: Only disclosures with a position in this stock (optional)
            page: Page number (optional)
            page_size: Page size (optional)

        Returns:
            List[FundMajorHolderDisclosure]: Disclosures, newest first
        """
        if region != Region.TR:
            raise ValueError("Fund major holders endpoint only works with the 'tr' region")

        params = {"region": region.value}
        if symbol is not None:
            params["symbol"] = symbol
        if stock_symbol is not None:
            params["stockSymbol"] = stock_symbol
        if page is not None:
            params["page"] = page
        if page_size is not None:
            params["pageSize"] = page_size.value

        response = self._client.get("v1/fund/major-holders", params=params)
        return [FundMajorHolderDisclosure(**data) for data in response]

    def get_price_v2(self, symbol: str, period: str, region: Region = Region.TR) -> FundPrices:
        """Retrieve historical price data for a TEFAS fund together with its status.

        Same prices as get_price, plus fund_status (None when the status cannot be retrieved).

        Args:
            symbol: Fund symbol (e.g., "AFA")
            period: Period (1H, 1A, 3A, 1Y, 3Y, 5Y)
            region: Region code (only 'tr' is supported) (default: tr)

        Returns:
            FundPrices: Fund status and price data
        """
        if region != Region.TR:
            raise ValueError("Fund price endpoint only works with the 'tr' region")

        params = {"symbol": symbol, "period": period, "region": region.value}

        response = self._client.get("v2/fund/price", params=params)
        return FundPrices(**response)
