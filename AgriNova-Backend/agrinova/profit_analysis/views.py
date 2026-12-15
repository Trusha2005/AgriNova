from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from farms.models import Farm
from recommendation.models import RecommendationHistory
from market_forecast.services.market_cache_service import MarketCacheService
from ml.market_model_manager import MarketModelManager
from ml.model_manager import ModelManager
from recommendation.season.season_service import determine_season
from recommendation.weather.weather_service import fetch_current_weather

from .services.cost_loader import CostLoaderService
from .services.profit_engine import ProfitEngine
from .models import ProfitAnalysisHistory

from recommendation.views import compute_farm_yield_summary

class ProfitAnalysisView(APIView):
    """
    Main API endpoint for Profit Analysis module.
    Automatically combines:
    - Farm data
    - Crop Recommendation / Yield Prediction
    - Weather Cache
    - Market Intelligence / Market Prediction (3-month predicted price)
    - Cost Dataset (CACP / DES government averages)
    - Temporary Cost Object with custom cost overrides support
    """
    permission_classes = [IsAuthenticated]

    def post(self, request):
        return self._process_profit_analysis(request, request.data)

    def get(self, request):
        return self._process_profit_analysis(request, request.query_params)

    def _process_profit_analysis(self, request, params):
        farm_id = params.get('farm_id')
        rec_id = params.get('rec_id')
        requested_crop = params.get('crop')
        custom_costs = params.get('custom_costs')

        if not farm_id:
            return Response({"success": False, "error": "farm_id parameter is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            farm = Farm.objects.get(id=farm_id, user=request.user)
        except Farm.DoesNotExist:
            return Response({"success": False, "error": "Farm not found."}, status=status.HTTP_404_NOT_FOUND)

        # 1. Fetch Recommendation History
        rec_history = None
        if rec_id:
            rec_history = RecommendationHistory.objects.filter(id=rec_id, user=request.user).first()
        if not rec_history:
            rec_history = RecommendationHistory.objects.filter(farm=farm, user=request.user).order_by('-created_at').first()

        # 2. Compute Yield using Single Source of Truth helper (100% identical to Yield Prediction page)
        summary_res = compute_farm_yield_summary(
            farm=farm,
            target_crop=requested_crop,
            rec_history=rec_history,
            requested_crop=requested_crop
        )

        target_crop = summary_res["target_crop"]
        total_yield_quintals = summary_res["total_expected_yield"]

        state = farm.state or "Gujarat"
        district = farm.district or "Rajkot"

        # 3. Fetch MarketCache and 3-Month Market Prediction Price
        market_cache = MarketCacheService.get_or_fetch_market_cache(target_crop, state, district)
        current_price_info = market_cache.current_price or {}
        history_records = market_cache.yearly_price_history or market_cache.monthly_price_history or market_cache.weekly_price_history or []

        predicted_3m_price = 0.0
        try:
            market_predictor = MarketModelManager.get_instance().get_predictor()
            pred_output = market_predictor.predict_market_intelligence(current_price_info, history_records)
            medium_term = pred_output.get("medium_term_months", [])
            if len(medium_term) >= 3:
                predicted_3m_price = float(medium_term[2].get("predicted_avg_price", 0.0))
            elif len(medium_term) > 0:
                predicted_3m_price = float(medium_term[0].get("predicted_avg_price", 0.0))
        except Exception:
            pass

        if predicted_3m_price <= 0:
            predicted_3m_price = float(current_price_info.get("modal_price") or 4500.0)

        # 5. Load Cost Dataset for Crop + State
        base_cost_dict = CostLoaderService.get_crop_cost(target_crop, state)

        # 6. Execute Profit Engine calculation using Temporary Cost Object
        analysis_res = ProfitEngine.calculate_profit_analysis(
            farm=farm,
            crop=target_crop,
            expected_yield_total_quintals=total_yield_quintals,
            predicted_market_price=predicted_3m_price,
            base_cost_dict=base_cost_dict,
            custom_cost_overrides=custom_costs
        )

        # Save history log record
        try:
            ProfitAnalysisHistory.objects.create(
                user=request.user,
                farm=farm,
                recommendation_history=rec_history,
                crop=target_crop,
                state=state,
                farm_area=float(farm.farm_area or 1.0),
                area_unit=analysis_res["farm_info"]["farm_area_unit"],
                expected_yield_total=total_yield_quintals,
                predicted_market_price=predicted_3m_price,
                cost_breakdown=analysis_res["cost_breakdown"],
                financial_summary=analysis_res["financial_summary"],
                scenarios=analysis_res["scenarios"],
                risk_analysis=analysis_res["risk_analysis"]
            )
        except Exception as e:
            print(f"[ProfitAnalysisHistory Save Error]: {e}")

        return Response({
            "success": True,
            "data": analysis_res
        }, status=status.HTTP_200_OK)
