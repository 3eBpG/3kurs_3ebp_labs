using System.Globalization;
using UnityEngine;
using UnityEngine.UI;

public class MenuUI : MonoBehaviour
{
    [Header("Поля ввода параметров")]
    public InputField conveyerSpeedInputField;
    public InputField conveyer2SpeedInputField;
    public InputField columnSpeedInputField;
    public InputField shoulderSpeedInputField;
    public InputField elbowSpeedInputField;
    public InputField spawnTimeInputField;

    [Header("Управляемые объекты")]
    public Conveyer conv;
    public Conveyer conv2;
    public FollowPuma column;
    public FollowPumaIK ik;

    [Header("Показатели процесса (UI Text)")]
    public Text failDetailPr;
    public Text avgTimeInSystem;

    [Header("Источники показателей")]
    public EndZone ez;
    public Spawner sp;

    void Update()
    {
        if (failDetailPr != null && sp != null)
        {
            failDetailPr.text = sp.failDetailPr.ToString("F2") + " %";
        }

        if (avgTimeInSystem != null && ez != null)
        {
            avgTimeInSystem.text = ez.avgTimeInSystem.ToString("F2") + " с";
        }
    }

    private bool TryParseFloat(InputField field, out float value)
    {
        value = 0f;
        if (field == null || string.IsNullOrWhiteSpace(field.text)) return false;

        string normalized = field.text.Trim().Replace(',', '.');
        return float.TryParse(normalized, NumberStyles.Float, CultureInfo.InvariantCulture, out value);
    }

    public void onConveyerSpeedButtonClick()
    {
        if (conv != null && TryParseFloat(conveyerSpeedInputField, out float val))
            conv.conveyerSpeed = val;
    }

    public void onConveyer2SpeedButtonClick()
    {
        if (conv2 != null && TryParseFloat(conveyer2SpeedInputField, out float val))
            conv2.conveyerSpeed = val;
    }

    public void onColumnSpeedButtonClick()
    {
        if (column != null && TryParseFloat(columnSpeedInputField, out float val))
            column.rotateSpeed = val;
    }

    public void onShoulderSpeedButtonClick()
    {
        if (ik != null && TryParseFloat(shoulderSpeedInputField, out float val))
            ik.rotateSpeed_sh = val;
    }

    public void onElbowSpeedButtonClick()
    {
        if (ik != null && TryParseFloat(elbowSpeedInputField, out float val))
            ik.rotateSpeed_el = val;
    }

    public void onSpawnTimeButtonClick()
    {
        if (sp != null && TryParseFloat(spawnTimeInputField, out float val) && val > 0.1f)
            sp.timeBtwSpawns = val;
    }
}