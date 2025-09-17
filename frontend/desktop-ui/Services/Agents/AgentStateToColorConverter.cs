using System;
using System.Globalization;
using System.Windows.Data;
using System.Windows.Media;

namespace NovaSignalDesktop.Services.Agents;

public class AgentStateToColorConverter : IValueConverter
{
    public object Convert(object value, Type targetType, object parameter, CultureInfo culture)
    {
        if (value is AgentState state)
        {
            return state switch
            {
                AgentState.Running => new SolidColorBrush(Color.FromRgb(40, 167, 69)),    // Green
                AgentState.Starting => new SolidColorBrush(Color.FromRgb(255, 193, 7)),   // Yellow
                AgentState.Stopping => new SolidColorBrush(Color.FromRgb(255, 193, 7)),   // Yellow
                AgentState.Error => new SolidColorBrush(Color.FromRgb(220, 53, 69)),       // Red
                AgentState.Stopped => new SolidColorBrush(Color.FromRgb(139, 148, 158)),   // Gray
                _ => new SolidColorBrush(Color.FromRgb(139, 148, 158))                     // Default Gray
            };
        }
        
        return new SolidColorBrush(Color.FromRgb(139, 148, 158)); // Default Gray
    }

    public object ConvertBack(object value, Type targetType, object parameter, CultureInfo culture)
    {
        throw new NotImplementedException();
    }
}