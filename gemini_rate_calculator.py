"""
Hotel Rate Calculator for Gemini Gems
Extraction and calculation logic from CSV rate files
"""

import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import os

class HotelRateCalculator:
    """Rate calculator that loads CSV files and performs calculations"""

    def __init__(self, csv_directory: str = "/home/gee_devops254/Downloads/Knowledge RAG/rate_csvs"):
        """
        Initialize the rate calculator with CSV files

        Args:
            csv_directory: Path to directory containing rate CSV files
        """
        self.csv_directory = csv_directory
        self.rate_plans = {}
        self.load_all_rate_plans()

    def load_all_rate_plans(self):
        """Load all rate plan CSV files"""
        rate_files = {
            "TOGRM": "TOGRM_rates.csv",
            "TOHMFS": "TOHMFS_rates.csv",
            "TOMIDER": "TOMIDER_rates.csv",
            "TOMILUX": "TOMILUX_rates.csv"
        }

        for plan_name, filename in rate_files.items():
            file_path = os.path.join(self.csv_directory, filename)
            if os.path.exists(file_path):
                df = pd.read_csv(file_path)
                self.rate_plans[plan_name] = self._parse_rate_plan(df, plan_name)

    def _parse_rate_plan(self, df: pd.DataFrame, plan_name: str) -> pd.DataFrame:
        """Parse rate plan and add date columns"""
        df = df.copy()

        # Parse date ranges
        if plan_name == "TOGRM":
            # Format: "16 Nov 25 - 21 Nov 25"
            df[['start_date', 'end_date']] = df['Date Range'].apply(
                lambda x: pd.Series(self._parse_date_range_togrm(x))
            )
        else:
            # Format: "28/12/2025 - 31/12/2025"
            df[['start_date', 'end_date']] = df['Date Range'].apply(
                lambda x: pd.Series(self._parse_date_range_slash(x))
            )

        # Drop rows with invalid dates
        df = df.dropna(subset=['start_date', 'end_date'])

        return df

    def _parse_date_range_togrm(self, date_str: str) -> Tuple[Optional[datetime], Optional[datetime]]:
        """Parse TOGRM date format: '16 Nov 25 - 21 Nov 25'"""
        try:
            parts = date_str.split(' - ')
            start = pd.to_datetime(parts[0], format='%d %b %y')
            end = pd.to_datetime(parts[1], format='%d %b %y')
            return start, end
        except:
            return None, None

    def _parse_date_range_slash(self, date_str: str) -> Tuple[Optional[datetime], Optional[datetime]]:
        """Parse slash date format: '28/12/2025 - 31/12/2025'"""
        try:
            parts = str(date_str).split(' - ')
            start = pd.to_datetime(parts[0].strip(), format='%d/%m/%Y')
            end = pd.to_datetime(parts[1].strip(), format='%d/%m/%Y')
            return start, end
        except:
            return None, None

    def get_rate_for_date(
        self,
        plan_name: str,
        date: datetime,
        room_type: str,
        occupancy: Optional[str] = None
    ) -> Optional[float]:
        """
        Get rate for a specific date

        Args:
            plan_name: Rate plan name (TOGRM, TOHMFS, etc.)
            date: Date to check
            room_type: Room type column name
            occupancy: Occupancy type (Single/Double) - only for TOGRM

        Returns:
            Rate value or None if not found
        """
        if plan_name not in self.rate_plans:
            return None

        df = self.rate_plans[plan_name]
        date = pd.to_datetime(date)

        # Find matching date range
        matching_rows = df[(df['start_date'] <= date) & (df['end_date'] >= date)]

        if matching_rows.empty:
            return None

        # Filter by occupancy if applicable
        if occupancy and 'Occupancy' in matching_rows.columns:
            matching_rows = matching_rows[matching_rows['Occupancy'] == occupancy]
            if matching_rows.empty:
                return None

        # Get rate for room type
        if room_type in matching_rows.columns:
            rate = matching_rows.iloc[0][room_type]
            return float(rate) if pd.notna(rate) else None

        return None

    def calculate_total_rate(
        self,
        plan_name: str,
        check_in: datetime,
        check_out: datetime,
        room_type: str,
        occupancy: Optional[str] = None,
        num_rooms: int = 1,
        meal_plan_rate: float = 0.0
    ) -> Dict:
        """
        Calculate total rate for a stay

        Args:
            plan_name: Rate plan name
            check_in: Check-in date
            check_out: Check-out date
            room_type: Room type
            occupancy: Occupancy type (Single/Double)
            num_rooms: Number of rooms
            meal_plan_rate: Meal plan rate per person per night

        Returns:
            Dictionary with calculation results
        """
        # Generate date range (excluding checkout date)
        date_range = pd.date_range(start=check_in, end=check_out - timedelta(days=1))

        daily_rates = []
        night_num = 1

        for date in date_range:
            # Get base rate
            rate = self.get_rate_for_date(plan_name, date, room_type, occupancy)

            if rate is None:
                rate = 0

            # Calculate meal plan for number of rooms
            meal_plan = meal_plan_rate * num_rooms

            # Calculate totals
            total_rate = rate + meal_plan
            tdf = 20  # Tourism Dirham Fee per room per night
            net_rate = total_rate + tdf
            base_rate = total_rate / 1.225  # Reverse VAT calculation (assuming 22.5% markup)

            daily_rates.append({
                'Night': f'Night {night_num}',
                'Date': date.strftime('%d/%m/%Y'),
                'Rate': rate,
                'Meal Plan': meal_plan,
                'Total Rate': total_rate,
                'TDF': tdf,
                'Net Rate': net_rate,
                'Base Rate': base_rate,
                'Notes': ''
            })
            night_num += 1

        # Calculate totals
        df_rates = pd.DataFrame(daily_rates)

        result = {
            'plan_name': plan_name,
            'check_in': check_in.strftime('%d/%m/%Y'),
            'check_out': check_out.strftime('%d/%m/%Y'),
            'room_type': room_type,
            'occupancy': occupancy,
            'num_rooms': num_rooms,
            'num_nights': len(daily_rates),
            'daily_breakdown': daily_rates,
            'totals': {
                'total_room_rate': df_rates['Rate'].sum(),
                'total_meal_plan': df_rates['Meal Plan'].sum(),
                'grand_total_rate': df_rates['Total Rate'].sum(),
                'total_tdf': df_rates['TDF'].sum(),
                'total_net_rate': df_rates['Net Rate'].sum(),
                'total_base_rate': df_rates['Base Rate'].sum()
            }
        }

        return result

    def get_available_room_types(self, plan_name: str) -> List[str]:
        """Get available room types for a rate plan"""
        if plan_name not in self.rate_plans:
            return []

        df = self.rate_plans[plan_name]

        # Find columns that contain room types
        exclude_cols = ['Season', 'Date Range', 'Occupancy', 'Notes', 'start_date', 'end_date']
        room_types = [col for col in df.columns if col not in exclude_cols]

        return room_types

    def get_rate_info(self, plan_name: str, date: datetime) -> Dict:
        """Get all rate information for a specific date"""
        if plan_name not in self.rate_plans:
            return {}

        df = self.rate_plans[plan_name]
        date = pd.to_datetime(date)

        matching_rows = df[(df['start_date'] <= date) & (df['end_date'] >= date)]

        if matching_rows.empty:
            return {}

        # Convert to dictionary
        info = matching_rows.iloc[0].to_dict()

        # Format dates
        info['start_date'] = info['start_date'].strftime('%d/%m/%Y')
        info['end_date'] = info['end_date'].strftime('%d/%m/%Y')

        return info

    def format_calculation_result(self, result: Dict) -> str:
        """Format calculation result as readable text"""
        output = []
        output.append("=" * 70)
        output.append("HOTEL RATE CALCULATION RESULT")
        output.append("=" * 70)
        output.append(f"\nRate Plan: {result['plan_name']}")
        output.append(f"Check-in: {result['check_in']}")
        output.append(f"Check-out: {result['check_out']}")
        output.append(f"Room Type: {result['room_type']}")
        if result['occupancy']:
            output.append(f"Occupancy: {result['occupancy']}")
        output.append(f"Number of Rooms: {result['num_rooms']}")
        output.append(f"Number of Nights: {result['num_nights']}")

        output.append("\n" + "-" * 70)
        output.append("DAILY BREAKDOWN")
        output.append("-" * 70)

        for day in result['daily_breakdown']:
            output.append(f"\n{day['Night']} - {day['Date']}")
            output.append(f"  Room Rate: AED {day['Rate']:,.2f}")
            if day['Meal Plan'] > 0:
                output.append(f"  Meal Plan: AED {day['Meal Plan']:,.2f}")
            output.append(f"  Total Rate: AED {day['Total Rate']:,.2f}")
            output.append(f"  TDF: AED {day['TDF']:,.2f}")
            output.append(f"  Net Rate: AED {day['Net Rate']:,.2f}")

        output.append("\n" + "=" * 70)
        output.append("TOTALS")
        output.append("=" * 70)
        totals = result['totals']
        output.append(f"Total Room Rate: AED {totals['total_room_rate']:,.2f}")
        output.append(f"Total Meal Plan: AED {totals['total_meal_plan']:,.2f}")
        output.append(f"Grand Total Rate: AED {totals['grand_total_rate']:,.2f}")
        output.append(f"Total TDF: AED {totals['total_tdf']:,.2f}")
        output.append(f"Total Net Rate: AED {totals['total_net_rate']:,.2f}")
        output.append(f"Total Base Rate: AED {totals['total_base_rate']:,.2f}")
        output.append("=" * 70)

        return "\n".join(output)


# Convenience functions for Gemini Gems to use directly

def calculate_hotel_rate(
    plan_name: str,
    check_in_date: str,
    check_out_date: str,
    room_type: str,
    occupancy: str = None,
    num_rooms: int = 1,
    meal_plan_rate: float = 0.0
) -> str:
    """
    Calculate hotel rate - Main function for Gemini Gems

    Args:
        plan_name: Rate plan (TOGRM, TOHMFS, TOMIDER, TOMILUX)
        check_in_date: Check-in date (format: YYYY-MM-DD or DD/MM/YYYY)
        check_out_date: Check-out date (format: YYYY-MM-DD or DD/MM/YYYY)
        room_type: Room type (e.g., "Superior Room (AED)", "Deluxe Room (AED)")
        occupancy: Occupancy type (Single or Double) - required for TOGRM
        num_rooms: Number of rooms (default: 1)
        meal_plan_rate: Meal plan rate per person per night (default: 0.0)

    Returns:
        Formatted calculation result as string
    """
    calculator = HotelRateCalculator()

    # Parse dates
    try:
        check_in = pd.to_datetime(check_in_date)
        check_out = pd.to_datetime(check_out_date)
    except:
        return "Error: Invalid date format. Use YYYY-MM-DD or DD/MM/YYYY"

    # Perform calculation
    result = calculator.calculate_total_rate(
        plan_name=plan_name,
        check_in=check_in,
        check_out=check_out,
        room_type=room_type,
        occupancy=occupancy,
        num_rooms=num_rooms,
        meal_plan_rate=meal_plan_rate
    )

    # Format and return
    return calculator.format_calculation_result(result)


def get_available_rooms(plan_name: str) -> str:
    """
    Get available room types for a rate plan

    Args:
        plan_name: Rate plan name (TOGRM, TOHMFS, TOMIDER, TOMILUX)

    Returns:
        List of available room types
    """
    calculator = HotelRateCalculator()
    room_types = calculator.get_available_room_types(plan_name)

    if not room_types:
        return f"No room types found for {plan_name}"

    output = [f"Available room types for {plan_name}:"]
    for i, room_type in enumerate(room_types, 1):
        output.append(f"{i}. {room_type}")

    return "\n".join(output)


def get_rate_for_date(
    plan_name: str,
    date: str,
    room_type: str,
    occupancy: str = None
) -> str:
    """
    Get rate for a specific date

    Args:
        plan_name: Rate plan name
        date: Date (YYYY-MM-DD or DD/MM/YYYY)
        room_type: Room type
        occupancy: Occupancy (Single/Double)

    Returns:
        Rate information for the date
    """
    calculator = HotelRateCalculator()

    try:
        date_obj = pd.to_datetime(date)
    except:
        return "Error: Invalid date format"

    rate = calculator.get_rate_for_date(plan_name, date_obj, room_type, occupancy)
    info = calculator.get_rate_info(plan_name, date_obj)

    if rate is None:
        return f"No rate found for {date} in {plan_name}"

    output = [f"Rate Information for {date}:"]
    output.append(f"Rate Plan: {plan_name}")
    output.append(f"Room Type: {room_type}")
    if occupancy:
        output.append(f"Occupancy: {occupancy}")
    output.append(f"Rate: AED {rate:,.2f}")

    if 'Season' in info:
        output.append(f"Season: {info['Season']}")
    if 'Notes' in info and pd.notna(info['Notes']):
        output.append(f"Notes: {info['Notes']}")

    return "\n".join(output)


# Example usage for testing
if __name__ == "__main__":
    print("Hotel Rate Calculator for Gemini Gems")
    print("=" * 70)

    # Example 1: Calculate rate
    print("\n[Example 1] Calculate 3-night stay:")
    result = calculate_hotel_rate(
        plan_name="TOGRM",
        check_in_date="2025-11-16",
        check_out_date="2025-11-19",
        room_type="Deluxe Room (AED)",
        occupancy="Double",
        num_rooms=2,
        meal_plan_rate=50.0
    )
    print(result)

    print("\n\n[Example 2] Get available rooms:")
    rooms = get_available_rooms("TOHMFS")
    print(rooms)

    print("\n\n[Example 3] Get rate for specific date:")
    rate_info = get_rate_for_date(
        plan_name="TOGRM",
        date="2025-11-16",
        room_type="Deluxe Room (AED)",
        occupancy="Double"
    )
    print(rate_info)
