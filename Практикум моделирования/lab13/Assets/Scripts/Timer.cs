using UnityEngine;

public class Timer : MonoBehaviour
{
    public float timeInSystem;

    void Start()
    {
        timeInSystem = 0f;
    }

    void Update()
    {
        timeInSystem += Time.deltaTime;
    }
}