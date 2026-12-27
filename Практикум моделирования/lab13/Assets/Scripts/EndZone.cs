using UnityEngine;

public class EndZone : MonoBehaviour
{
    public float avgTimeInSystem;

    private float sumTimeInSystem;
    private int detailCount;

    void Start()
    {
        avgTimeInSystem = 0f;
        sumTimeInSystem = 0f;
        detailCount = 0;
    }

    void Update()
    {
        if (detailCount != 0)
        {
            avgTimeInSystem = sumTimeInSystem / detailCount;
        }
    }

    private void OnTriggerEnter(Collider other)
    {
        if (other.CompareTag("Detail_1"))
        {
            Timer timer = other.GetComponent<Timer>();
            if (timer != null)
            {
                sumTimeInSystem += timer.timeInSystem;
                detailCount++;
            }

            Destroy(other.gameObject);
        }
    }
}