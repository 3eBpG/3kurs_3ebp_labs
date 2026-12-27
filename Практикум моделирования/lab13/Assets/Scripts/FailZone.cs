using UnityEngine;

public class FailZone : MonoBehaviour
{
    public int failDetail;

    void Start()
    {
        failDetail = 0;
    }

    private void OnTriggerEnter(Collider other)
    {
        if (other.CompareTag("Detail_1") || other.gameObject.name.Contains("Detail_2"))
        {
            if (other.CompareTag("Detail_1"))
            {
                failDetail++;
            }

            Destroy(other.gameObject);
        }
    }
}